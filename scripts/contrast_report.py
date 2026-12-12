"""Audit the registered C02 replication set and render its results."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from contrast_study import METHODS, SCENARIOS
from matplotlib.backends.backend_pdf import PdfPages

from countercheck.config import ROOT
from countercheck.storage import read

BASE = ROOT / "artifacts/c02"
NAMES = ["DM", "IPW", "SNIPW", "DR", "Switch-DR", "SNDR", "DRps", "DRos", "C02"]
LABELS = [
    "Poor overlap",
    "Simpson",
    "Limited model",
    "Rare clicks",
    "Hidden bias",
    "Replay",
    "Drift",
]
NAVY = "#15354b"
GREEN = "#006d65"
RUST = "#ae4723"


def audit():
    summary = read(BASE / "final/summary.json")
    results = []
    for j, name in enumerate(SCENARIOS):
        first = 10000 + 1000 * j
        n = 300 if not j else 100
        runs = [read(BASE / f"final/{name}-{seed}.json") for seed in range(first, first + n)]
        if [r["seed"] for r in runs] != list(range(first, first + n)) or summary[name][
            "completed"
        ] != n:
            raise ValueError("Incomplete C02 study. See per-seed errors.")
        for m in METHODS:
            v = summary[name]["methods"][m]
            err = np.asarray([r["truth"] - r["point"][m] for r in runs]) * 100
            np.testing.assert_allclose(
                [np.linalg.norm(err) / np.sqrt(n), -err.mean(), abs(err).mean()],
                [v["rmse_pp"], v["bias_pp"], v["mae_pp"]],
                atol=1e-12,
            )
            results.append(
                dict(
                    scenario=name,
                    method=m,
                    n=n,
                    rmse_pp=v["rmse_pp"],
                    bias_pp=v["bias_pp"],
                    mae_pp=v["mae_pp"],
                    candidate_minus_method_pp=v["delta_pp"],
                    lower_pp=v["paired95_pp"][0],
                    upper_pp=v["paired95_pp"][1],
                )
            )
    data = pd.DataFrame(results)
    data.to_csv(BASE / "metrics.csv", index=False)
    return data


def page(number, title):
    f = plt.figure(figsize=(8.27, 11.69))

    def text(x, y, s, size=10, c=NAVY, bold=False):
        f.text(
            x,
            y,
            s,
            va="top",
            fontsize=size,
            color=c,
            weight="bold" if bold else "normal",
            linespacing=1.48,
        )

    text(0.075, 0.95, "COUNTERCHECK    /    METHODS STUDY     •     C02", 10, GREEN, True)
    text(0.075, 0.91, title, 21, NAVY, True)
    text(
        0.075,
        0.05,
        "TEAM SKY     /     900 fresh simulations     •     6 exploratory comparisons",
        8,
        GREEN,
        True,
    )
    text(0.91, 0.05, str(number), 9, GREEN, True)
    return f, text


def report():
    data = audit()
    obd = pd.read_csv(BASE / "obd/comparison.csv")
    if len(obd) != 54 or obd.groupby("method").run_id.nunique().min() != 6:
        raise ValueError("Check real-data coverage")
    obs = obd.groupby("method").abs_gap_pp.mean()
    main = data[data.scenario == "overlap"].set_index("method")
    a = main.loc["dr"]
    b = main.loc["c02"]
    pct = 100 * (1 - b.rmse_pp / a.rmse_pp)
    with PdfPages(BASE / "CounterCheck-C02.pdf") as pdf:
        f, t = page(1, "When a rare action carries too much weight")
        t(
            0.075,
            0.85,
            "We compared nine ways to estimate the difference between two recommendation\nrules on the original audience. Poor overlap means the old rule rarely chose\nsome actions the new rule needs us to evaluate.",
            11,
        )
        t(0.075, 0.755, f"{pct:.1f}% lower root mean squared error than DR", 16, GREEN, True)
        t(
            0.075,
            0.715,
            f"Across 300 independent simulations, error fell from {a.rmse_pp:.4f} to {b.rmse_pp:.4f} percentage points (pp).\nThe paired 95% interval for the difference in RMSE was [{a.lower_pp:.4f}, {a.upper_pp:.4f}] pp.",
        )
        ax = f.add_axes([0.24, 0.38, 0.64, 0.26])
        ax.barh(
            NAMES,
            main.rmse_pp,
            color=[GREEN if m == "c02" else RUST if m == "dr" else "#92b8bd" for m in METHODS],
        )
        for i, v in enumerate(main.rmse_pp):
            ax.text(v + 0.018, i, f"{v:.4f}", va="center", fontsize=9)
        ax.set_xlim(0, 1.64)
        ax.invert_yaxis()
        ax.spines[:].set_visible(False)
        ax.set_xlabel("Poor-overlap RMSE in pp   /   lower is better")
        t(0.075, 0.295, "The trade-off", 13, RUST, True)
        t(
            0.075,
            0.26,
            f"Mean signed error moved from {a.bias_pp:+.4f} pp for DR to {b.bias_pp:+.4f} pp for C02. Reducing the\ninfluence of unusually large weights lowered overall squared error at the cost of bias.\nSwitch-DR and DM had slightly smaller RMSE than C02. The paired differences\nagainst those two methods were inconclusive.",
        )
        t(0.075, 0.157, "How the calculation changes", 13, GREEN, True)
        t(
            0.075,
            0.127,
            "DR multiplies a prediction error by the difference d between the policies’ importance\nweights. C02 uses d / (1 + d²/n) instead, where n is the number of source rows. At\nn = 20,000, a difference of 200 becomes about 67. Small differences barely change.",
        )
        pdf.savefig(f)
        plt.close(f)
        f, t = page(2, "Does the result carry over?")
        t(0.075, 0.85, "Synthetic checks with known truth", 14, GREEN, True)
        t(
            0.075,
            0.812,
            "Each dataset contained 20,000 decisions per period. All methods shared the same\nheld-out predictions. We compared before-population effects. Lower RMSE is better.",
        )
        xs = [0.075, 0.32, 0.42, 0.55, 0.68, 0.81]
        for x, name in zip(xs, ["Scenario", "Runs", "DR", "DRos", "C02", "Best RMSE"], strict=True):
            t(x, 0.744, name, 9, GREEN, True)
        for i, case in enumerate(SCENARIOS):
            z = data[data.scenario == case].set_index("method")
            items = [
                LABELS[i],
                str(z.n.iloc[0]),
                *[f"{z.loc[m].rmse_pp:.4f}" for m in ("dr", "dros", "c02")],
                f"{z.rmse_pp.min():.4f}",
            ]
            for x, s in zip(xs, items, strict=True):
                t(x, 0.711 - i * 0.029, s, 9)
        t(
            0.075,
            0.495,
            "Only the poor-overlap comparison against DR was confirmatory. The test required a\n10% observed reduction and a paired 95% interval excluding zero in favor of C02.\nWe resampled whole simulation seeds 10,000 times. Hidden bias remains unresolved.",
        )
        t(0.075, 0.397, "Full Open Bandit Dataset   /   exploratory", 14, GREEN, True)
        t(
            0.075,
            0.36,
            "Mean absolute gap to observed opposite-arm click rate, in percentage points.\nEach of six previously inspected comparisons contributes equally.",
        )
        for i, m in enumerate(METHODS):
            x = 0.075 + (i % 3) * 0.291
            t(x, 0.299 - (i // 3) * 0.031, NAMES[i], 9, NAVY, True)
            t(x + 0.13, 0.299 - (i // 3) * 0.031, f"{obs[m]:.6f}", 9)
        t(
            0.075,
            0.19,
            "C02 and DRos were nearly indistinguishable here. Observed rates are noisy. The\nfrozen policy differs from historical behavior and support is uncertain in reverse.\nAll six original verdicts remain withheld. DR remains the primary estimator.",
            10,
            RUST,
        )
        t(
            0.075,
            0.105,
            "Methods • Su et al., ICML 2020, shrinkage estimators. OBP self-normalized DR.\nData • ZOZO Open Bandit Dataset 1.0, CC BY 4.0, Saito et al. Study details in\ndocs/NOVELTY_AND_ABLATIONS.md. All results are specific to these settings.",
            8,
        )
        pdf.savefig(f)
        plt.close(f)


if __name__ == "__main__":
    report()
