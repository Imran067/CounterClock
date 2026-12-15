"""C01 extension. Binary iid synthetic data with known constant marginal assignment."""

import argparse
import subprocess
from importlib.metadata import version
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from threadpoolctl import threadpool_limits

from countercheck.config import ROOT, load
from countercheck.estimators import validate
from countercheck.experiments import binary, code_hash, synthetic_meta
from countercheck.inference import infer
from countercheck.reporting import interval, primary
from countercheck.storage import now, read, save, sha
from countercheck.synthetic import generate, seeds


def region(data, target, reference, level):
    """Outer confidence region for population uplift, distinct from empirical MSM."""
    validate(data, 2)
    if not (0 <= target <= 1 and 0 <= reference <= 1 and np.isfinite(level) and level >= 1):
        raise ValueError("Invalid policies or odds factor")
    p = np.where(data.action == 1, data.pscore, 1 - data.pscore)
    if not data.reward.isin([0, 1]).all() or not ((p > 0) & (p < 1)).all() or np.ptp(p) > 1e-12:
        raise ValueError("Requires binary rewards and constant supported nominal probabilities")
    bounds = []
    for a, prob in enumerate([1 - p[0], p[0]]):
        y = data.loc[data.action == a, "reward"]
        lo, hi = (
            binomtest(int(y.sum()), len(y)).proportion_ci(0.975, method="exact")
            if len(y)
            else (0.0, 1.0)
        )
        low = prob + (1 - prob) / level
        high = prob + (1 - prob) * level
        bounds.append((max(low * lo, 1 - high * (1 - lo)), min(high * hi, 1 - low * (1 - hi))))
    (l0, h0), (l1, h1) = bounds
    return sorted([(target - reference) * (l1 - h0), (target - reference) * (h1 - l0)])


def trial(config, seed):
    c = config.model_copy(update={"seed": seed})
    s = c.simulation
    if s.overlap_strength or c.model.fold_strategy != "iid":
        raise ValueError("Study assumes constant marginal assignment and iid sampling")
    data, _, oracle, _ = generate(c)
    t, r = s.target_action1_probability, s.reference_action1_probability
    estimates, _, decision, _, folds = infer(data, binary(t), binary(r), c, synthetic_meta(c))
    dr = interval(primary({"estimates": estimates}))
    ranges = {"dr": [dr["lower"], dr["upper"]]}
    for level in (1, 2, 8, 16):
        ranges[str(level)] = region(data, t, r, level)
    return dict(
        ranges=ranges,
        streams=seeds(seed),
        folds=folds,
        verdict=decision["status"],
        truth=oracle["uplift"],
        lambda_true=oracle["lambda_true"],
    )


def summarize(rows):
    out = {}
    for method in rows[0]["ranges"]:
        lo, hi = np.array([row["ranges"][method] for row in rows]).T
        truth = np.array([row["truth"] for row in rows])
        covered = int(((lo <= truth) & (truth <= hi)).sum())
        wrong = int((((lo > 0) & (truth <= 0)) | ((hi < 0) & (truth >= 0))).sum())
        called = int(((lo > 0) | (hi < 0)).sum())
        out[method] = dict(
            covered=covered,
            wilson95=list(binomtest(covered, len(rows)).proportion_ci(method="wilson")),
            width_pp=float(np.mean(hi - lo) * 100),
            directional=called,
            wrong=wrong,
            wrong_given_call=wrong / called if called else None,
        )
    return out


def main(phase):
    dest = ROOT / "artifacts/c01/confounding" / phase
    dest.mkdir(parents=True, exist_ok=True)
    spec = dict(
        core=code_hash(),
        script=sha(Path(__file__).read_bytes()),
        versions={p: version(p) for p in ("numpy", "scipy", "lightgbm", "pandas")},
        configs={},
    )
    for j, name in enumerate(("confounding", "simpson")):
        c = load(ROOT / f"configs/{name}.yaml")
        first = 31000 + 1000 * j
        spec["configs"][name] = dict(
            config=c.model_dump(mode="json"),
            seeds=list(range(first, first + 100) if phase == "final" else range(first - 2, first)),
        )
    path = dest / "spec.json"
    if path.exists():
        if read(path)["spec"] != spec:
            raise ValueError("Study changed")
    else:
        save(
            path,
            dict(
                spec=spec,
                started=now(),
                revision=subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
                ).strip(),
            ),
        )
    result = {}
    for name, params in spec["configs"].items():
        c = load(ROOT / f"configs/{name}.yaml")
        rows = []
        for seed in params["seeds"]:
            path = dest / f"{name}-{seed}.json"
            if not path.exists():
                row = dict(seed=seed, scenario=name, started=now())
                try:
                    row.update(trial(c, seed))
                except Exception as exc:
                    row["error"] = repr(exc)
                tmp = path.with_suffix(".tmp")
                save(tmp, row)
                tmp.replace(path)
            rows.append(read(path))
        good = [row for row in rows if "error" not in row]
        result[name] = dict(
            attempts=len(rows),
            completed=len(good),
            failures=len(rows) - len(good),
            methods=summarize(good) if good else {},
        )
        print(name, len(good), flush=True)
    save(dest / "summary.json", result)
    if any(x["failures"] for x in result.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["pilot", "final"])
    with threadpool_limits(limits=1):
        main(parser.parse_args().phase)
