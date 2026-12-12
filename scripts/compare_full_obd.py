"""Check saved evidence and compare full OBD campaigns with the sample."""

import csv
import re
from pathlib import Path

import jsonschema
import matplotlib.pyplot as plt
import numpy as np
import pyarrow.parquet as pq
from matplotlib.backends.backend_pdf import PdfPages

from countercheck.config import ROOT
from countercheck.obd import _source
from countercheck.storage import read

BASE = ROOT / "artifacts/full-study"
GROUPS = ("sample", "all", "men", "women")
DIRECTIONS = ("random_to_bts", "bts_to_random")


def check(folder: Path):
    r = read(folder / "run.json")
    jsonschema.validate(r, read(ROOT / "schemas/run-result.schema.json"))
    if r["status"] != "completed":
        raise ValueError(folder)
    for f in r["artifacts"]:
        if _source(folder / f["path"])["sha256"] != f["sha256"]:
            raise ValueError(f["path"])
    cfg = read(folder / "config.resolved.json")
    if folder.parent.name == "sample":
        original = ROOT / "artifacts/obd" / folder.name / "run.json"
        if original.exists():
            prior = read(original)
            for k in ("estimates", "benchmark", "diagnostics", "verdict"):
                if r[k] != prior[k]:
                    raise ValueError(f"Sample differs in {k}")
    elif cfg["obd"]["row_limit_per_arm"] is not None:
        raise ValueError("Unexpected row cap")
    dr = next(v for v in r["estimates"] if v["method"] == "dr")
    interval = next(v for v in dr["intervals"] if v["target_quantity"] == "uplift")
    d = r["diagnostics"]
    arm = folder.name.split("_to_")[0]
    n = d["n_rows"]
    counts = r["provenance"]["row_counts"]
    if (
        n != counts[arm + "_eligible"]
        or n != pq.ParquetFile(folder / "observed.parquet").metadata.num_rows
    ):
        raise ValueError("Missing eligible rows")
    stats = np.zeros(5)
    for batch in pq.ParquetFile(folder / "scores.parquet").iter_batches(
        columns=["reward", "target_weight", "q_factual", "q_target"]
    ):
        reward, w, q, m = (v.to_numpy() for v in batch.columns)
        stats += [len(w), reward.sum(), w.sum(), (w * w).sum(), (m + w * (reward - q)).sum()]
    ess = d["target_weights"]["ess"]
    np.testing.assert_allclose(
        [stats[0], stats[1], stats[2] ** 2 / stats[3], stats[4] / n],
        [n, d["n_positive_rewards"], ess, dr["target_value"]],
        rtol=1e-10,
    )
    audit = read(folder / "audit.json")
    return dict(
        dataset=folder.parent.name,
        direction=folder.name,
        raw=counts[arm + "_raw"],
        eligible=n,
        clicks=d["n_positive_rewards"],
        ess=ess,
        ess_pct=100 * ess / n,
        target_pct=100 * dr["target_value"],
        observed_opposite_pct=100 * r["benchmark"]["target_value"],
        abs_gap_pp=100 * abs(dr["target_value"] - r["benchmark"]["target_value"]),
        uplift_pp=100 * dr["uplift"],
        lower_pp=100 * interval["lower"],
        upper_pp=100 * interval["upper"],
        width_pp=100 * (interval["upper"] - interval["lower"]),
        policy_max_abs_error=audit["policy_audit"].get("max_abs_error"),
        verdict=r["verdict"]["status"],
        reasons=" / ".join(r["verdict"]["reasons"]),
        run_id=r["run_id"],
    )


def timing(name):
    s = (BASE / f"{name}.log").read_text()
    if "Exit status: 0" not in s:
        raise ValueError(name)
    t = re.search(r"m:ss\): ([0-9:.]+)", s)[1]
    seconds = sum(60**i * float(v) for i, v in enumerate(reversed(t.split(":"))))
    return seconds, int(re.search(r"resident set size \(kbytes\): (\d+)", s)[1]) / 1024


def write_csv(name, rows):
    with (BASE / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def main():
    rows = [check(BASE / g / d) for g in GROUPS for d in DIRECTIONS]
    times = []
    for g in GROUPS:
        seconds, peak = timing(g + "-run")
        times.append(
            dict(
                dataset=g,
                seconds=seconds,
                peak_MiB=peak,
                index_seconds=timing(g + "-index")[0] if g != "sample" else 0,
            )
        )
    write_csv("comparison.csv", rows)
    write_csv("resources.csv", times)
    with PdfPages(BASE / "CounterCheck-Full-OBD.pdf") as pdf:
        plot(pdf, rows, times)


def plot(pdf, rows, times):
    fig = plt.figure(figsize=(8.27, 11.69))
    navy = "#12334a"
    teal = "#007469"
    rust = "#ae4825"

    def label(x, y, text, size=10, color=navy, bold=False):
        fig.text(
            x, y, text, fontsize=size, color=color, weight="bold" if bold else "normal", va="top"
        )

    label(
        0.07, 0.958, "COUNTERCHECK    /    FULL OPEN BANDIT DATASET     •     F01", 10, teal, True
    )
    label(0.07, 0.92, "More evidence, persistent limits", 22, navy, True)
    label(
        0.07,
        0.875,
        "First recommendation slot, November 2019. Each point is a cross-fitted doubly robust\n(DR) effect against the source arm. Lines show paired 95% bootstrap intervals.",
        11,
    )
    ax = fig.add_axes([0.29, 0.585, 0.61, 0.235])
    for i, r in enumerate(rows):
        color = teal if i % 2 == 0 else rust
        ax.plot([r["lower_pp"], r["upper_pp"]], [i, i], color=color, lw=2)
        ax.scatter(r["uplift_pp"], i, color=color, s=28)
    names = [
        r["dataset"].title() + ("   R → BTS" if i % 2 == 0 else "   BTS → R")
        for i, r in enumerate(rows)
    ]
    ax.set_yticks(range(8), names)
    ax.invert_yaxis()
    ax.axvline(0, ls="--", lw=1, color=navy)
    ax.set_xlabel("Estimated effect in percentage points (pp)")
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", alpha=0.2)
    label(0.07, 0.525, "How close was DR to the other arm’s observed click rate?", 13, navy, True)
    label(
        0.07,
        0.496,
        "R denotes Random. BTS denotes Bernoulli Thompson sampling. Gap is absolute.",
        9,
    )
    xs = [0.07, 0.268, 0.418, 0.514, 0.65, 0.749, 0.867]
    for x, k in zip(
        xs,
        ["Source → target", "Eligible", "Clicks", "ESS", "DR rate", "Other arm", "Gap (pp)"],
        strict=True,
    ):
        label(x, 0.464, k, 9, teal, True)
    for i, r in enumerate(rows):
        for x, k in zip(
            xs,
            [
                names[i],
                f"{r['eligible']:,}",
                f"{r['clicks']:,}",
                f"{r['ess']:,.0f}",
                f"{r['target_pct']:.3f}%",
                f"{r['observed_opposite_pct']:.3f}%",
                f"{r['abs_gap_pp']:.3f}",
            ],
            strict=True,
        ):
            label(x, 0.439 - i * 0.024, k, 9)
    withheld = sum(r["verdict"] == "no_verdict" for r in rows[2:])
    label(
        0.07,
        0.231,
        f"Full-release decisions withheld   {withheld} of {len(rows) - 2}",
        13,
        rust,
        True,
    )
    label(
        0.07,
        0.201,
        "The frozen BTS target differs from recorded selection probabilities. In reverse, BTS\nlogs cannot establish support for every item Random might display. More clicks do\nnot resolve these issues. The opposite arm is a noisy benchmark. ESS is effective\nsample size. Intervals use 500 six-hour block draws with predictions held fixed.",
        10,
    )
    label(0.07, 0.119, "Local resources for both directions per campaign", 11, teal, True)
    label(
        0.07,
        0.094,
        "    ".join(
            f"{t['dataset'].title()}  {t['seconds']:.1f} s / {t['peak_MiB']:.0f} MiB" for t in times
        ),
        9,
    )
    label(
        0.07,
        0.07,
        "Wall time and peak resident memory exclude extraction, indexing and policy export.\nSource • ZOZO Open Bandit Dataset 1.0, CC BY 4.0. Saito et al., arXiv 2008.07146.",
        9,
    )
    pdf.savefig(fig)
    plt.close(fig)


if __name__ == "__main__":
    main()
