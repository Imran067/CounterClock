"""C01. Vary only the diagnostic gate applied to a frozen DR interval."""

import argparse
import resource
import time
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from threadpoolctl import threadpool_limits

from countercheck.config import load
from countercheck.evaluation import replication
from countercheck.experiments import code_hash
from countercheck.storage import now, read, save, sha


def compare(result: dict) -> dict:
    if result["diagnostics"]["support_assessment"] != "verified":
        raise ValueError("Unsupported comparison")
    base = {"negative": -1, "positive": 1}.get(result["verdict"]["interval_direction"], 0)
    gated = {"harmed": -1, "improved": 1}.get(result["verdict"]["status"], 0)
    if gated and gated != base:
        raise ValueError("Inconsistent direction")
    truth = np.sign(result["truth"]["uplift"])
    return dict(
        seed=result["seed"], scenario=result["scenario"], base=base, gated=gated, truth=int(truth)
    )


def summary(rows: list) -> dict:
    successful = [r for r in rows if "error" not in r]
    output = dict(attempted=len(rows), failed=len(rows) - len(successful))
    for key in ["base", "gated"]:
        decisions = [r for r in successful if r[key]]
        wrong = sum(r[key] != r["truth"] for r in decisions)
        output[key] = dict(
            decisions=len(decisions),
            rate=len(decisions) / len(rows),
            abstain=len(successful) - len(decisions),
            wrong=wrong,
            unconditional=wrong / len(rows),
            conditional=wrong / len(decisions) if decisions else None,
        )
    for label, count in [
        ("prevented", output["base"]["wrong"] - output["gated"]["wrong"]),
        ("lost", output["base"]["decisions"] - output["gated"]["decisions"]),
    ]:
        output[label] = dict(
            count=count,
            rate=count / len(rows),
            wilson=list(binomtest(count, len(rows)).proportion_ci(method="wilson")),
        )
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["pilot", "final"])
    args = parser.parse_args()
    root = Path("artifacts/ablation") / args.phase
    root.mkdir(exist_ok=True, parents=True)
    count = 2 if args.phase == "pilot" else 50
    start = time.monotonic()
    identity = dict(code=code_hash(), script=sha(Path(__file__).read_bytes()), phase=args.phase)
    cases = ["simpson", "overlap"]
    identity["configs"] = [load("configs/" + k + ".yaml").model_dump() for k in cases]
    if (root / "spec.json").exists() and read(root / "spec.json") != identity:
        raise ValueError("Changed protocol")
    save(root / "spec.json", identity)
    rows = []
    with threadpool_limits(1):
        for i, k in enumerate(cases):
            c = load("configs/" + k + ".yaml")
            first = (300 if args.phase == "pilot" else 400) + i * count
            for c.seed in range(first, first + count):
                file = root / f"{c.seed}.json"
                if not file.exists():
                    try:
                        result = replication(c)
                    except Exception as exc:
                        result = dict(seed=c.seed, scenario=c.name, error=str(exc))
                    save(file, result)
                result = read(file)
                rows.append(result if "error" in result else compare(result))
    save(root / "pairs.json", rows)
    report = dict(
        finished=now(),
        seconds=time.monotonic() - start,
        peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        all=summary(rows),
        strata={
            name: summary([r for r in rows if r["scenario"] == name])
            for name in sorted({r["scenario"] for r in rows})
        },
    )
    save(root / "summary.json", report)
    print(report)
    if report["all"]["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
