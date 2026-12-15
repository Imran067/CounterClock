"""Paired C02 nuisance-model ablation on fresh synthetic logs."""

import argparse
import subprocess
from importlib.metadata import version
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from countercheck.config import ROOT, Config, load
from countercheck.contrast import contrasts
from countercheck.crossfit import cross_fit
from countercheck.experiments import code_hash
from countercheck.storage import now, read, save, sha
from countercheck.synthetic import generate, seeds

CASES = {"weak": 21000, "reversed": 22000, "moderate": 23000}
MODELS = ("lightgbm", "logistic")


def settings(case, seed, family):
    if case not in CASES or family not in MODELS:
        raise ValueError("Unknown model or scenario")
    cfg = load(ROOT / "configs/overlap.yaml").model_dump()
    cfg["seed"] = seed
    cfg["model"]["family"] = family
    sim = cfg["simulation"]
    if case == "reversed":
        sim["q_base"] = [row[::-1] for row in sim["q_base"]]
    if case == "moderate":
        sim["overlap_strength"] = 4.0
    return Config.model_validate(cfg)


def trial(case, seed):
    cfg = settings(case, seed, MODELS[0])
    data, _, truth, _ = generate(cfg)
    s = cfg.simulation
    target, reference = [
        np.array([1 - p, p])
        for p in (s.target_action1_probability, s.reference_action1_probability)
    ]
    points, manifests = {}, {}
    for family in MODELS:
        table, folds = cross_fit(data, target, reference, settings(case, seed, family))
        if any(f["model"] != family for f in folds):
            raise ValueError("Unexpected fallback")
        manifests[family] = folds
        for method, value in contrasts(table, cfg.estimation.switch_tau, observed=False).items():
            points[f"{family}_{method}"] = value
    if len({tuple(f["held_hash"] for f in folds) for folds in manifests.values()}) != 1:
        raise ValueError("Unpaired folds")
    return dict(point=points, folds=manifests, streams=seeds(seed), truth=truth["uplift"])


def summarize(rows, seed):
    good = [r for r in rows if "error" not in r]
    out = dict(
        attempts=len(rows), completed=len(good), failures=len(rows) - len(good), bootstrap_seed=seed
    )
    if not good:
        return out
    methods = list(good[0]["point"])
    errors = 100 * np.array([[r["point"][m] - r["truth"] for m in methods] for r in good])
    rmse = np.sqrt((errors**2).mean(axis=0))
    rng = np.random.default_rng(seed)
    draws = np.concatenate(
        [
            np.sqrt((errors[rng.integers(len(good), size=(100, len(good)))] ** 2).mean(axis=1))
            for _ in range(100)
        ]
    )
    idx = methods.index("logistic_c02")
    out["methods"] = {
        m: dict(
            rmse_pp=rmse[j],
            bias_pp=errors[:, j].mean(),
            mae_pp=abs(errors[:, j]).mean(),
            delta_pp=rmse[idx] - rmse[j],
            paired95_pp=np.quantile(draws[:, idx] - draws[:, j], [0.025, 0.975]).tolist(),
        )
        for j, m in enumerate(methods)
    }
    return out


def main(phase):
    folder = ROOT / "artifacts/c02/models" / phase
    folder.mkdir(parents=True, exist_ok=True)
    count = 2 if phase == "pilot" else 100
    spec = dict(
        core=code_hash(),
        script=sha(Path(__file__).read_bytes()),
        versions={p: version(p) for p in ("numpy", "scikit-learn", "lightgbm", "pandas")},
        count=count,
        configs={
            case: [
                settings(case, start - count if phase == "pilot" else start, f).model_dump(
                    mode="json"
                )
                for f in MODELS
            ]
            for case, start in CASES.items()
        },
    )
    path = folder / "spec.json"
    if path.exists():
        if read(path)["spec"] != spec:
            raise ValueError("Changed study, preserve results")
    else:
        save(
            path,
            dict(
                spec=spec,
                revision=subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
                ).strip(),
                started=now(),
            ),
        )
    summary = {}
    for case, configs in spec["configs"].items():
        first = configs[0]["seed"]
        rows = []
        for seed in range(first, first + count):
            dest = folder / f"{case}-{seed}.json"
            if not dest.exists():
                row = dict(case=case, seed=seed, started=now())
                try:
                    row.update(trial(case, seed))
                except Exception as exc:
                    row["error"] = repr(exc)
                tmp = dest.with_suffix(".tmp")
                save(tmp, row)
                tmp.replace(dest)
            rows.append(read(dest))
        summary[case] = summarize(rows, first + 50000)
        print(case, summary[case]["completed"], flush=True)
    save(folder / "summary.json", summary)
    if any(v["failures"] for v in summary.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("pilot", "final"))
    with threadpool_limits(limits=1):
        main(parser.parse_args().phase)
