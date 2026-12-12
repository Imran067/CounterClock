"""C02. Freeze point estimates, then score them against evaluator-only truth."""

import argparse
import resource
import time

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from countercheck.config import ROOT, load
from countercheck.contrast import METHODS, contrasts
from countercheck.crossfit import cross_fit
from countercheck.experiments import code_hash
from countercheck.storage import now, read, save, sha
from countercheck.synthetic import generate, seeds

SCENARIOS = ("overlap", "simpson", "misspecified", "rare_rewards", "confounding", "replay", "drift")
DRAWS = 10000


def replicate(path, seed):
    c = load(path)
    c.seed = seed
    s = c.simulation

    def policy(p):
        return np.array([1 - p, p])

    df, _, oracle, _ = generate(c)
    table, folds = cross_fit(
        df, policy(s.target_action1_probability), policy(s.reference_action1_probability), c
    )
    values = contrasts(table, c.estimation.switch_tau, observed=False)
    return dict(folds=folds, streams=seeds(seed), point=values, truth=oracle["uplift"])


def summarize(rows, seed):
    good = [r for r in rows if "error" not in r]
    result = dict(attempts=len(rows), completed=len(good), failures=len(rows) - len(good))
    if not good:
        return result
    # Same resampled datasets for every method. Rows here are independent seeds.
    err = 100 * np.array([[r["point"][m] - r["truth"] for m in METHODS] for r in good])
    rmse = np.sqrt(np.mean(err**2, axis=0))
    rng = np.random.default_rng(seed)
    rep = []
    for _ in range(DRAWS // 100):
        ids = rng.integers(len(err), size=(100, len(err)))
        rep.append(np.sqrt(np.mean(err[ids] ** 2, axis=1)))
    draw = np.concatenate(rep)
    result["methods"] = {}
    for j, m in enumerate(METHODS):
        diff = draw[:, -1] - draw[:, j]
        result["methods"][m] = dict(
            rmse_pp=rmse[j],
            mae_pp=np.abs(err[:, j]).mean(),
            bias_pp=err[:, j].mean(),
            delta_pp=rmse[-1] - rmse[j],
            paired95_pp=np.quantile(diff, [0.025, 0.975]).tolist(),
        )
    return result


def real():
    # Previously inspected OBD records. Hold the reference factual.
    rows = []
    for campaign in ("all", "men", "women"):
        for direction in ("random_to_bts", "bts_to_random"):
            folder = ROOT / "artifacts/full-study" / campaign / direction
            path = folder / "scores.parquet"
            record = read(folder / "run.json")
            if record["status"] != "completed" or sha(path.read_bytes()) != next(
                x["sha256"] for x in record["artifacts"] if x["path"] == path.name
            ):
                raise ValueError("Unverified saved scores")
            table = pd.read_parquet(
                path, columns=["reward", "q_factual", "q_target", "target_weight"]
            )
            values = contrasts(
                table, load(folder / "config.resolved.json").estimation.switch_tau, observed=True
            )
            for v in record["estimates"]:
                if v["method"] in values:
                    np.testing.assert_allclose(values[v["method"]], v["uplift"], atol=1e-12, rtol=0)
            for method, v in values.items():
                target = v + table.reward.mean()
                rows.append(
                    dict(
                        campaign=campaign,
                        direction=direction,
                        run_id=record["run_id"],
                        method=method,
                        uplift_pp=100 * v,
                        abs_gap_pp=100 * abs(target - record["benchmark"]["target_value"]),
                        original_verdict=record["verdict"]["status"],
                    )
                )
    return rows


def main(phase):
    start = time.monotonic()
    out = ROOT / "artifacts/c02" / phase
    out.mkdir(exist_ok=True, parents=True)
    paths = [ROOT / "configs" / (s + ".yaml") for s in SCENARIOS]
    spec = dict(
        phase=phase,
        core=code_hash(),
        script=sha((ROOT / "scripts/contrast_study.py").read_bytes()),
        methods=list(METHODS),
        configs={p.name: sha(p.read_bytes()) for p in paths},
        draws=DRAWS,
    )
    if (out / "spec.json").exists() and read(out / "spec.json") != spec:
        raise ValueError("Study changed, preserve existing results")
    save(out / "spec.json", spec)
    if phase == "obd":
        rows = real()
        pd.DataFrame(rows).to_csv(out / "comparison.csv", index=False)
        print(pd.DataFrame(rows).groupby("method").abs_gap_pp.mean())
        return
    summary = {}
    for j, (name, path) in enumerate(zip(SCENARIOS, paths, strict=True)):
        first = 700 + 10 * j if phase == "pilot" else 10000 + 1000 * j
        count = 2 if phase == "pilot" else (300 if j == 0 else 100)
        rows = []
        for seed in range(first, first + count):
            dest = out / f"{name}-{seed}.json"
            if not dest.exists():
                row = dict(seed=seed, scenario=name, started=now())
                try:
                    row.update(replicate(path, seed))
                except Exception as exc:
                    row["error"] = repr(exc)
                tmp = dest.with_suffix(".tmp")
                save(tmp, row)
                tmp.replace(dest)
            rows.append(read(dest))
        summary[name] = summarize(rows, 81000 + j)
        print(name, summary[name]["completed"], "of", count, flush=True)
        save(out / "summary.json", summary)
    save(
        out / "resources.json",
        dict(
            seconds=time.monotonic() - start,
            peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        ),
    )
    if any(r["failures"] for r in summary.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=["pilot", "final", "obd"])
    with threadpool_limits(limits=1):
        main(p.parse_args().phase)
