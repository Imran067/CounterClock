"""CounterCheck local dashboard. All inference runs through the application service."""

import base64
import csv
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import streamlit as st
from jsonschema import ValidationError

from countercheck import display_data as viz
from countercheck import reporting as view
from countercheck.config import ROOT, Config, load
from countercheck.estimate_rows import display_estimates
from countercheck.experiments import code_hash, run
from countercheck.storage import digest

ARTIFACTS = ROOT / "artifacts"
if os.getenv("COUNTERCHECK_HOSTED") == "1":
    # Keep shared study summaries read-only and scope generated runs to this session.
    if "workspace" not in st.session_state:
        st.session_state.workspace = TemporaryDirectory(prefix="countercheck-")
    RUN_ROOT = Path(st.session_state.workspace.name)
else:
    RUN_ROOT = ARTIFACTS

PRESETS = {
    "Population shift · Simpson": "simpson",
    "Poor overlap": "overlap",
    "Missing reward features": "misspecified",
    "Rare rewards": "rare_rewards",
    "Hidden confounding": "confounding",
    "Uniform logging and replay": "replay",
    "Reward drift": "drift",
    "Quick check · smoke": "smoke",
}


def settings() -> Config:
    """Build a fresh validated configuration on changes. No evaluation occurs here."""
    with st.sidebar:
        epoch = st.session_state.get("reset_count", 0)
        preset = PRESETS[st.selectbox("Scenario", list(PRESETS), key=f"preset_{epoch}")]
        config = load(f"configs/{preset}.yaml").model_dump()
        sim = config["simulation"]
        model = config["model"]

        def control(name: str, label: str, low: float, high: float, step: float) -> None:
            sim[name] = st.slider(
                label,
                low,
                high,
                sim[name],
                step,
                format="percent" if high == 1.0 and low == 0.0 else None,
                key=f"{epoch}_{preset}_{name}",
            )

        control("p_heavy_before", "Heavy users before", 0.0, 1.0, 0.05)
        control("p_heavy_after", "Heavy users after", 0.0, 1.0, 0.05)
        st.markdown("**New policy**")
        control("target_action1_probability", "Chance of showing item 1", 0.0, 1.0, 0.01)
        st.caption(
            f"Item 0 gets the remaining {1 - sim['target_action1_probability']:.0%}. "
            f"The old policy shows item 1 {sim['reference_action1_probability']:.0%} of the time."
        )
        with st.expander("Logging and rewards", key=f"logging_{epoch}"):
            st.caption("Stronger selection reduces support for some actions in each segment.")
            control("overlap_strength", "Selection by user segment", 0.0, 8.0, 0.25)
            control("drift_log_odds_after", "After-period reward drift · log odds", -3.0, 3.0, 0.25)
            st.caption("An unobserved factor can influence both assignment and reward.")
            control("hidden_assignment_strength", "Hidden effect on assignment", 0.0, 4.0, 0.25)
            control("hidden_outcome_strength", "Hidden effect on reward", -3.0, 3.0, 0.25)
            model["feature_set"] = (
                "action_only"
                if st.checkbox(
                    "Omit user segment from reward model",
                    model["feature_set"] == "action_only",
                    key=f"{epoch}_{preset}_omit",
                )
                else "context_and_action"
            )
            config["inference"]["formal_bound"]["enabled"] = (
                config["inference"]["formal_bound"]["enabled"]
                and not sim["hidden_assignment_strength"]
            )
        with st.expander("Sample and seed", key=f"sample_{epoch}"):
            n = st.number_input(
                "Rows per period", 100, 50000, sim["n_before"], 100, key=f"{epoch}_{preset}_n"
            )
            sim["n_before"] = sim["n_after"] = n
            config["seed"] = st.number_input(
                "Seed", 0, 2**32 - 1, config["seed"], key=f"{epoch}_{preset}_seed"
            )
        st.caption(
            f"{sim['n_before']:,} visits · {config['inference']['bootstrap_replicates']} paired draws"
        )
        if preset == "smoke":
            st.warning("Pipeline check only. The small sample cannot establish coverage.")
    return Config.model_validate(config)


def theme() -> None:
    root = Path(__file__).parent
    css = (root / "theme.css").read_text()
    for family, name in (
        ("Inter", "inter"),
        ("Manrope", "manrope"),
        ("IBM Plex Mono", "ibm-plex-mono"),
    ):
        path = next((root / "fonts").glob(f"{name}-latin-*.woff2"))
        blob = base64.b64encode(path.read_bytes()).decode("ascii")
        weight = "600" if name.startswith("ibm") else "100 900"
        css += f"@font-face{{font-family:'{family}';font-weight:{weight};font-display:swap;src:url(data:font/woff2;base64,{blob}) format('woff2')}}"
    st.html(f"<style>{css}</style>")


def plot(
    title: str,
    rows: list[dict],
    x: str,
    y: str,
    *,
    kind: str = "bar",
    group: str = "",
    interval: bool = False,
) -> None:
    """Render only aggregate records. Keep exact labels available in the chart menu."""
    if not rows:
        return
    st.markdown(f"**{title}**")

    def field(name):
        categorical = isinstance(rows[0][name], str)
        return {
            "field": name,
            "type": "nominal" if categorical else "quantitative",
            **({"sort": None} if categorical else {}),
        }

    enc = {
        "x": field(x),
        "y": field(y),
        "tooltip": [
            {"field": key, "type": "nominal" if isinstance(value, str) else "quantitative"}
            for key, value in rows[0].items()
        ],
    }
    if group:
        enc["color"] = {
            **field(group),
            "scale": {"range": ["#60A5FA", "#2DD4BF"]},
            "legend": {
                "orient": "top",
                "symbolOpacity": 1,
                "symbolType": "circle",
                "symbolSize": 95,
            },
        }
    layer = []
    if kind == "line":
        layer.append(
            {
                "mark": {"type": "rule", "strokeDash": [5, 4], "color": "#CCDDEE"},
                "data": {"values": [{}]},
                "encoding": {"y": {"datum": 0}},
            }
        )
    if kind == "point" and not interval:
        enc["y"]["scale"] = {"zero": False}
        enc["color"] = {
            "condition": {"test": "datum.Estimator == 'CAS'", "value": "#FBBF24"},
            "value": "#60A5FA",
        }
    if interval:
        enc["y"]["title"] = None
        enc["x"]["scale"] = {"zero": True, "padding": 12}
        layer.append(
            {
                "mark": {"type": "rule", "strokeWidth": 2, "color": "#CBD5E1"},
                "data": {"values": [{}]},
                "encoding": {"x": {"datum": 0}},
            }
        )
        layer.append(
            {
                "mark": {
                    "type": "rule",
                    "strokeWidth": 5,
                    "strokeCap": "round",
                    "color": "#60A5FA",
                },
                "encoding": {**enc, "x": {**field("Lower"), "title": x}, "x2": {"field": "Upper"}},
            }
        )
    layer.append(
        {
            "mark": {
                "type": kind,
                "color": "#2DD4BF",
                "filled": kind != "line",
                "strokeWidth": 2.6,
                **({"stroke": "#09131F", "opacity": 1} if interval else {}),
                "size": {"line": 3, "point": 185 if interval else 100}.get(kind, 25),
            },
            "encoding": enc,
        }
    )
    if kind == "line":
        layer.append(
            {
                "mark": {
                    "type": "point",
                    "opacity": 0.95 if len(rows) < 40 else 0.08,
                    "size": 46,
                    "filled": True,
                },
                "encoding": enc,
            }
        )
    if kind == "point" and not interval:
        layer.append(
            {
                "transform": [
                    {"filter": "datum.Estimator == 'CAS' || datum.Estimator == 'DR · primary'"}
                ],
                "mark": {
                    "type": "text",
                    "fontSize": 14,
                    "fontWeight": "bold",
                    "align": "left",
                    "dx": {"expr": "datum.Estimator == 'CAS' ? -38 : 15"},
                    "dy": {"expr": "datum.Estimator == 'CAS' ? -12 : 23"},
                },
                "encoding": {**enc, "text": field("Estimator")},
            }
        )
    spec = {
        "background": "#131C29",
        "height": 200 if interval else 230,
        "padding": {"top": 12, "left": 12, "right": 12, "bottom": 12},
        "layer": layer,
        "config": {
            "view": {"stroke": None},
            "axis": {
                "gridColor": "#263548",
                "domain": False,
                "labelFontSize": 13,
                "titleFontSize": 14,
                "titlePadding": 12,
                "labelColor": "#D1DCEB",
                "titleColor": "#F1F5F9",
                "tickCount": 5,
                "labelOverlap": True,
            },
            "legend": {"labelColor": "#F1F5F9", "titleColor": "#A8B6C9", "labelFontSize": 13},
        },
    }
    st.vega_lite_chart(data=rows, spec=spec, theme=None, width="stretch")


def research() -> None:
    st.subheader("Research and benchmarks")
    st.write("**Contrast-Aware Shrinkage (CAS)** · Experimental comparison only")
    st.write(
        "CAS reduces the influence of unusually large differences between policy weights, making comparisons less sensitive to extreme observations."
    )
    st.caption(
        "Su et al. (2020) introduced the shrinkage map. We apply it once to the signed difference d = target weight − reference weight. DR remains primary."
    )
    st.markdown("**g(d) = d / (1 + d²/n)**   ·   n is the number of logged source rows.")
    n = st.select_slider(
        "Illustrative source rows", options=[500, 2000, 5000, 10000, 20000, 50000], value=20000
    )
    series = viz.shrinkage_series(n)
    plot(
        "How strongly does a single prediction error count?",
        series,
        "Difference",
        "Coefficient",
        kind="line",
        group="Method",
    )
    demo = next(row for row in series if row["Difference"] == 200 and row["Method"] == "CAS")
    st.caption(
        f"At d = 200, CAS uses {demo['Coefficient']:.2f} instead of 200. Shrinking a correction can also increase bias. This control changes the illustration only."
    )
    file = ARTIFACTS / "c02/metrics.csv"
    if file.exists():
        with file.open() as f:
            sample = [r for r in csv.DictReader(f) if r["scenario"] == "overlap"]
        names = {**view.METHODS, "c02": "CAS", "sndr": "SNDR", "drps": "DRps", "dros": "DRos"}
        rows = [
            {
                "Estimator": names[r["method"]],
                "RMSE (pp)": float(r["rmse_pp"]),
                "Bias (pp)": float(r["bias_pp"]),
            }
            for r in sample
        ]
        plot(
            "Weak overlap · 300 paired simulations",
            rows,
            "Bias (pp)",
            "RMSE (pp)",
            kind="point",
            group="",
        )
        st.caption(
            "Gold marks CAS. Lower RMSE is better. Points near zero on the horizontal axis have smaller absolute bias. Several methods nearly coincide."
        )
        st.table(
            [
                {
                    k: f"{v:+.4f}"
                    if k == "Bias (pp)"
                    else f"{v:.4f}"
                    if isinstance(v, float)
                    else v
                    for k, v in r.items()
                }
                for r in rows
            ]
        )
    else:
        st.info("Per-method metrics are unavailable. The saved study summary follows.")


def rates_strip(pair: tuple[float, float]) -> None:
    before, after = pair
    st.html(
        f'<div class="preview-rate"><span>Before</span>{before:.2%}<span>→ &nbsp; After</span>{after:.2%}</div>'
    )


def overview(record: dict, directory: Path, policy_label: str | None = None) -> None:
    est = record["estimand"]
    d = record["diagnostics"]
    verdict = record["verdict"]
    dr = view.primary(record)
    naive = record["naive"]
    synthetic_run = record["dataset"]["kind"] == "synthetic"
    labels = {
        "harmed": "Evidence of harm",
        "improved": "Evidence supports improvement",
        "no_verdict": "No reliable verdict · withheld",
        "inconclusive": "Inconclusive evidence",
    }
    status = verdict["status"]
    st.html(f'<div role="heading" aria-level="2" class="verdict {status}">{labels[status]}</div>')
    if verdict["status"] == "no_verdict":
        reasons = dict.fromkeys([*d["warnings"], *verdict["reasons"]])
        plain = {
            "Policy discrepancy exceeds prespecified tolerance.": "The reconstructed policy differs from logged choices. Request the deployed probabilities by time.",
            "target weights fail ESS or concentration threshold.": "Too few observations carry the target estimate.",
            "reference weights fail ESS or concentration threshold.": "The reference estimate also relies on concentrated weights.",
        }
        st.warning(" ".join(plain.get(r, r) for r in reasons) + " Estimates are descriptive only.")
    st.write(
        policy_label
        or f"{est['target_policy_id']} versus {est['reference_policy_id'] or 'observed logger'} · "
        f"{est['population']} · {est['time_window']}"
    )
    interval = view.interval(dr)
    ends = [interval["lower"], interval["upper"]] if interval.get("status") == "available" else []
    effect = dr.get("uplift")
    # Shared, symmetric axis with breathing room beyond the furthest interval end.
    extent = max(abs(v) for v in (naive["gap"], effect, *ends, 0.0001) if v is not None)
    step = 10 ** math.floor(math.log10(extent)) / 2
    limit = math.ceil(1.1 * extent / step) * step
    with st.container(key="comparison"):
        if pair := viz.rates(record):
            rates_strip(pair)
        for index, (label, value) in enumerate(
            [
                ("Observed change in clicks", naive["gap"]),
                (
                    "Estimated effect for the original audience"
                    if synthetic_run
                    else "Estimated effect for the source arm",
                    effect,
                ),
            ]
        ):
            a, b = st.columns([2, 3], vertical_alignment="center")
            a.metric(label, view.points(value))
            if value is not None:
                width = 50 * value / limit
                whisker = ""
                if index and ends:
                    lo, hi = [50 + 50 * v / limit for v in ends]
                    whisker = f'<span class="whisker" style="left:{lo}%;width:{hi - lo}%"></span>'
                b.html(
                    f'<div class="scale {"effect" if index else "raw"}" '
                    f'title="{label} · {value * 100:+.3f} pp" aria-hidden="true">'
                    f'<div class="ticks"><span>−{100 * limit:g} pp</span><span>0</span>'
                    f"<span>+{100 * limit:g} pp</span></div>"
                    f'<b style="left:{50 + min(width, 0)}%;width:{abs(width)}%"></b>'
                    f'<i style="left:{50 + width}%"></i>{whisker}</div>'
                )
        if ends:
            st.markdown(
                f"**DR {effect * 100:+.3f} pp** &nbsp; · &nbsp; Paired {interval['confidence_level']:.0%} interval **[{100 * ends[0]:+.3f}, {100 * ends[1]:+.3f}] pp**"
            )
        else:
            st.write("Paired DR interval unavailable")
        st.caption(
            "Percentage points (pp) · DR target − reference · Paired bootstrap with predictions and policies held fixed."
            if interval.get("nuisance_mode") == "fixed_nuisance"
            else view.bootstrap_note(dr)
        )
    if synthetic_run and effect is not None and verdict["status"] in ("harmed", "improved"):
        direction = "fewer" if effect < 0 else "more"
        st.markdown(
            f"**About {abs(effect) * 10000:,.0f} {direction} clicks per 10,000 recommendations** for the original audience."
        )
    if (
        synthetic_run
        and naive["gap"] is not None
        and effect is not None
        and naive["gap"] * effect < 0
    ):
        st.caption(
            "The signs reverse. DR fixes the original audience. The raw change can also reflect who visited and when."
        )
    if synthetic_run and record["sensitivity"]["bounds"]:
        st.caption(
            "Hidden bias · "
            + view.tipping(record["sensitivity"])
            + " See Sensitivity for the odds model."
        )
    st.write(f"**Support {d['support_assessment']}** · {view.weight_note(d['target_weights'])}")
    st.caption(" ".join(verdict["assumptions"]))
    if not synthetic_run:
        st.caption(
            "The raw gap compares different arms and periods. The DR comparison uses only the source arm as its reference."
        )
    st.caption(
        f"Observed comparison · {naive['before_description']} → {naive['after_description']}"
    )
    with st.container(border=True):
        st.markdown("**Evaluation only**")
        st.write(view.benchmark_note(record))
        bmk = record["benchmark"]
        st.caption(" ".join([bmk["cohort_description"], *bmk["limitations"]]))
        if naive["decomposition"]:
            dec = naive["decomposition"]
            plot(
                "Simulator only · why the expected rate changes",
                [
                    {"Source": k.title(), "Contribution (pp)": 100 * dec[k]}
                    for k in ("policy", "composition", "drift")
                ],
                "Contribution (pp)",
                "Source",
            )
            st.caption(
                "  ·  ".join(
                    f"{k.title()} {view.points(dec[k])}" for k in ("policy", "composition", "drift")
                )
            )
            st.caption(
                "Change the policy first, then the population, then the reward environment. Another order can assign the changes differently."
            )


def methods(record: dict, directory: Path) -> None:
    st.subheader("Estimator comparison")
    estimates = display_estimates(record)
    rows = []
    for row in estimates:
        ci = view.interval(row)
        if row["uplift"] is not None and ci.get("status") == "available":
            rows.append(
                {
                    "Method": view.METHODS[row["method"]],
                    "Effect (pp)": 100 * row["uplift"],
                    "Lower": 100 * ci["lower"],
                    "Upper": 100 * ci["upper"],
                }
            )
    plot(
        "Policy effects · dots show estimates, lines show paired intervals",
        rows,
        "Effect (pp)",
        "Method",
        kind="point",
        interval=True,
    )
    with st.container(key="method_values"):
        # Older Streamlit processes can retain a formatter that includes every row.
        st.table(view.comparison({**record, "estimates": estimates}))
    st.caption(
        "Policy values are click rates. Effects are percentage points (pp). Both policies use the same resampled visits."
    )
    st.write(
        "DR combines predictions with weighted residuals. DM relies on the reward model. IPW weights observed outcomes. SNIPW normalizes those weights. Switch-DR can trade bias for stability by dropping large-weight corrections."
    )
    for row in estimates:
        notes = [row["reason"], *row["limitations"]]
        if any(notes):
            st.caption(view.METHODS[row["method"]] + " · " + " ".join(filter(None, notes)))
    with st.expander("Intervals, thresholds and method settings"):
        st.json(estimates)


def checks(record: dict, directory: Path) -> None:
    d = record["diagnostics"]
    params = view.primary(record).get("parameters", {})
    st.subheader("Overlap and information")
    st.write(
        f"{d['n_rows']:,} observations · {d['n_positive_rewards']:,} positive rewards · "
        f"{record['dataset']['pscore_source'].replace('_', ' ')} propensities"
    )
    st.write(f"**Support {d['support_assessment']}** · {d['support_reason']}")
    limits = d["thresholds"]
    st.markdown("**Evidence Reliability Gate**")
    st.caption(
        f"At least {limits['min_positive_rewards']} clicks and {limits['min_ess']:g} effective visits "
        f"({limits['min_ess_ratio']:.0%} of rows minimum). No visit may carry more than "
        f"{limits['max_weight_share']:.0%} of the total weight."
    )
    rows = []
    for label in ("target", "reference"):
        w = d[label + "_weights"]
        if w:
            rows.append(
                {
                    "Policy": label.title(),
                    "Effective visits": f"{w['ess']:,.1f}"
                    if w["ess"] is not None
                    else "Unavailable",
                    "Effective share": f"{w['ess_ratio']:.2%}"
                    if w["ess_ratio"] is not None
                    else "Unavailable",
                    "Largest share of weight": f"{w['max_weight_share']:.3%}"
                    if w["max_weight_share"] is not None
                    else "Unavailable",
                }
            )
    if rows:
        with st.container(key="gate_checks"):
            st.table(rows)
    st.caption(
        "Effective sample size (ESS) shows how many visits the estimate relies on after weighting. "
        "These screening thresholds cannot guarantee reliability."
    )
    weights = [
        {"Policy": k.title(), "Effective share (%)": 100 * d[k + "_weights"]["ess_ratio"]}
        for k in ("target", "reference")
        if d[k + "_weights"] and d[k + "_weights"]["ess_ratio"] is not None
    ]
    plot(
        "Overlap diagnostic · effective share of source rows",
        weights,
        "Effective share (%)",
        "Policy",
    )
    st.caption(
        f"Configured minimum share {d['thresholds']['min_ess_ratio']:.1%}. Small shares mean a few observations dominate."
    )
    counts = viz.weight_counts(directory, record)
    if counts:
        plot("Target importance weights · row counts by range", counts, "Rows", "Weight")
        st.caption(
            "Each range includes its lower endpoint. Large weights amplify individual prediction errors."
        )
    with st.expander("Weight tails and diagnostic rules"):
        st.caption(
            "On 100 paired simulations the gate reduced decisions from 67 to 47. "
            "Neither rule made a wrong call. A safety improvement was not demonstrated."
        )
        st.json(d)
    st.subheader("Reward fitting")
    st.write(f"{params.get('model', 'Unavailable')} · {params.get('folds', 'Unknown')} folds")
    st.write(view.bootstrap_note(view.primary(record)))
    st.subheader("Truncated IPW lower bound")
    bound = params.get("formal_bound", {})
    if bound.get("status") == "available":
        st.write(f"Target value lower bound · {view.rate(bound['lower'])}")
        st.write(f"Prespecified cap {bound['cap']:g} · failure probability δ = {bound['delta']:g}")
        st.caption(
            "Requires independent rows, a fixed policy, support, bounded rewards, correct propensities and a prespecified cap."
        )
    else:
        st.info(bound.get("reason") or "No supported formal bound for this run.")
    with st.expander("Bound assumptions and fit metadata"):
        st.json(params)


def sensitivity(record: dict, directory: Path) -> None:
    st.subheader("Sensitivity to a specified hidden-confounding model")
    s = record["sensitivity"]
    st.write(view.tipping(s))
    if s["bounds"]:
        st.write(
            "The binary globally normalized MSM uses nominal propensities at Λ = 1. Larger Λ permits greater distortion of the assignment odds."
        )
        st.write(
            f"**Nominal normalized effect** · {view.points(s['bounds'][0]['lower_uplift'])}. This can differ from DR."
        )
        st.info(
            "The empirical sensitivity range excludes sampling uncertainty. It is not a confidence interval."
        )
        points = [
            {"Λ": r["lambda"], "Effect (pp)": 100 * r[k + "_uplift"], "Bound": k.title()}
            for r in s["bounds"]
            for k in ("lower", "upper")
        ]
        plot(
            "How far can the normalized effect move?",
            points,
            "Λ",
            "Effect (pp)",
            kind="line",
            group="Bound",
        )
        st.caption(
            "When the range touches zero, the assumed distortion can erase the direction. Λ is a hypothetical limit on the odds ratio."
        )
        st.table(
            [
                {
                    "Λ": row["lambda"],
                    "Lower effect": view.points(row["lower_uplift"]),
                    "Upper effect": view.points(row["upper_uplift"]),
                }
                for row in s["bounds"]
            ]
        )
    st.caption(" ".join([s["scope"], *s["limitations"]]))


def exports(record: dict, directory: Path) -> None:
    st.subheader("Export this evaluation")
    st.caption(
        "Download the comparison as a single CSV. Values are probabilities. The report and plots show effects in percentage points."
    )
    files = {
        "verdict.html": "text/html",
        "comparison.csv": "text/csv",
        "run.json": "application/json",
        "config.resolved.json": "application/json",
        **{
            f"figures/{name}.png": "image/png"
            for name in ["estimates", "composition", "sensitivity"]
        },
    }
    # Keep the report prominent and separate the data downloads from chart images.
    report_slot = st.container()
    data, charts = st.columns(2)
    json_exports = st.expander("Reproducibility files (JSON)")
    for name, mime in files.items():
        path = directory / name
        if (
            name == "config.resolved.json"
            and not path.exists()
            and record["dataset"]["kind"] == "obd"
        ):
            path = directory.parent / name
        if path.is_file():
            slot = {
                "text/html": report_slot,
                "text/csv": data,
                "application/json": json_exports,
                "image/png": charts,
            }[mime]
            slot.download_button(
                "Export Report" if name == "verdict.html" else f"Download {path.name}",
                path.read_bytes(),
                file_name=path.name,
                mime=mime,
                icon=":material/download:",
                type="primary" if name == "verdict.html" else "secondary",
                on_click="ignore",
                width="stretch",
            )
    with st.expander("Reproduce this run"):
        st.code(view.command(record, directory), language="bash", wrap_lines=True)
    with st.expander("Provenance and configuration"):
        st.json(record["provenance"])
        config = directory / "config.resolved.json"
        if not config.exists() and record["dataset"]["kind"] == "obd":
            config = directory.parent / config.name
        if config.is_file():
            st.json(json.loads(config.read_text()))


def display(
    record: dict, directory: Path, stale: bool = False, policy_label: str | None = None
) -> None:
    dataset = record["dataset"]
    for error in record["errors"]:
        st.error(f"{error['message']} {error['remedy']}")
    if record["status"] in {"blocked", "failed"}:
        st.warning("No reliable verdict. Required inputs or computations are unavailable.")
        exports(record, directory)
        return
    overview_tab, methods_tab, evidence_tab, sensitivity_tab, exports_tab = st.tabs(
        ["Overview", "Estimators", "Evidence checks", "Sensitivity", "Exports"],
        key=f"results_{record['run_id']}_{stale}",
    )
    with overview_tab:
        overview(record, directory, policy_label)
    with methods_tab:
        methods(record, directory)
    with evidence_tab:
        checks(record, directory)
    with sensitivity_tab:
        sensitivity(record, directory)
    with exports_tab:
        if stale:
            st.warning("Run the current settings or restore the previous inputs to export.")
        else:
            exports(record, directory)
        with st.expander("Run Details", expanded=False):
            st.caption(f"Dataset · {dataset['name']}")
            st.caption(f"Run ID · {record['run_id']}")
            st.caption(f"Created · {record['provenance']['created_at']}")
            if dataset["kind"] == "obd":
                st.write(
                    f"**{dataset['source_status'].replace('_', ' ')}** · "
                    + " ".join(dataset["notes"])
                )
                st.json(dataset["cohort"])


def restore_defaults() -> None:
    # A reset starts a new preview, even if the last run used the default inputs.
    # Keep completed runs available for an explicit, cached re-evaluation.
    state = st.session_state
    state.reset_count = state.get("reset_count", 0) + 1
    state.pop("active", None)
    state["just_reset"] = True


def preview_panel(cfg: Config) -> None:
    sim = cfg.simulation
    before, after = viz.preview(cfg)
    change = view.points(after - before)
    st.html(
        f"""
        <section class="lab-preview" aria-label="Observed click rates">
          <div class="rate-head"><strong>Observed click rates</strong>
            <span>Simulation · {sim.n_before:,} visits per period</span></div>
          <div class="rate-values">
            <div>Before<strong>{before:.2%}</strong></div>
            <div>After<strong>{after:.2%}</strong></div>
            <div>Observed change<strong>{change}</strong></div>
          </div>
          <p>This change is in percentage points (pp). Run the evaluation to compare both policies
          on the original audience.</p>
        </section>
        """
    )

    def bar(share: float, label: str) -> str:
        return (
            f'<div class="lab-bar"><span>{label}</span>'
            f'<div><i style="width:{share:.6%}"></i></div><b>{share:.0%}</b></div>'
        )

    st.html(
        f"""
        <div class="lab-inputs">
          <section><h3>Audience mix</h3><p>Share of heavy users</p>
            {bar(sim.p_heavy_before, "Before")}{bar(sim.p_heavy_after, "After")}
          </section>
          <section><h3>Policy comparison</h3><p>Chance of recommending item 1</p>
            {bar(sim.reference_action1_probability, "Reference")}
            {bar(sim.target_action1_probability, "Target")}
          </section>
        </div>
        """
    )
    if sim.overlap_strength or sim.hidden_assignment_strength:
        st.caption(
            "The logging rule varies by visit. Its observed click rate can differ from "
            "the reference policy’s rate even for the same audience."
        )
    st.caption("Adjust the audience or new policy in the sidebar. Actual sample shares may vary.")


def synthetic() -> None:
    cfg = settings()
    # The synthetic inputs are generated entirely from this config and versioned code.
    key = digest([cfg.model_dump(), code_hash()])
    state = st.session_state
    cache = state.setdefault("runs", {})
    reset = state.pop("just_reset", False)
    with st.container(key="lab_toolbar"):
        summary, actions = st.columns([2, 3], vertical_alignment="center")
        with actions.container(horizontal=True, horizontal_alignment="right", key="lab_actions"):
            evaluate = st.button(
                "Run Evaluation", icon=":material/play_arrow:", type="primary", key="evaluate"
            )
            st.button(
                "Reset Scenario",
                icon=":material/restart_alt:",
                on_click=restore_defaults,
                key="reset_scenario",
            )
    if evaluate:
        try:
            cached = key in cache
            if cached:
                result, directory = cache[key]
            else:
                directory = RUN_ROOT / "dashboard" / f"{key[:12]}-{uuid4().hex[:8]}"
                with st.spinner(
                    "Generating logs, fitting reward models and estimating uncertainty…"
                ):
                    result = run(cfg, directory)
                view.validate(result)
                if result["status"] != "completed":
                    raise ValueError(result["errors"])
                cache[key] = result, directory
            state["active"] = key, cfg.seed, cached, cfg.simulation
        except Exception as exc:
            st.error(f"Analysis {key[:12]} failed. {exc}")
    with summary:
        if "active" not in state or state["active"][0] != key:
            st.subheader("Ready to run", anchor=False)
            prefix = "Defaults restored · " if reset else ""
            st.caption(f"{prefix}{cfg.name.replace('_', ' ').title()} · seed {cfg.seed}")
        else:
            st.subheader("Evaluation results", anchor=False)
    if "active" not in state:
        preview_panel(cfg)
        return
    selected, seed, cached, original = state["active"]
    result, directory = cache[selected]
    provenance = (
        f"{'Cached' if cached else 'Computed'} · seed {seed} · Simulation · "
        f"{result['dataset']['name'].replace('_', ' ').title()} · Heavy users "
        f"{original.p_heavy_before:.0%} → {original.p_heavy_after:.0%} · "
        f"{original.n_before:,} rows per period"
    )
    policy_label = (
        f"Item 1 probability for the original audience · Reference "
        f"{original.reference_action1_probability:.0%} · Target {original.target_action1_probability:.0%}"
    )
    if selected != key:
        st.warning("Settings changed. Run the evaluation to update the estimate.")
        preview_panel(cfg)
        with st.expander("Previous evaluation · earlier settings"):
            st.caption(provenance)
            display(result, directory, stale=True, policy_label=policy_label)
        return
    st.caption(provenance)
    display(result, directory, policy_label=policy_label)


def saved_synthetic() -> None:
    st.subheader("Saved synthetic run")
    directories = sorted(
        path.parent
        for pattern in ("*/run.json", "*/evaluation/run.json", "dashboard/*/run.json")
        for path in RUN_ROOT.glob(pattern)
        if path.resolve().is_relative_to(RUN_ROOT.resolve())
    )
    if not directories:
        st.info("No synthetic reports saved yet. Run the synthetic lab to create one.")
        return
    directories.sort(key=lambda folder: folder != RUN_ROOT / "simpson")
    directory = st.selectbox(
        "Saved report", directories, format_func=lambda p: str(p.relative_to(RUN_ROOT))
    )
    try:
        record = json.loads((directory / "run.json").read_text())
        view.validate(record)
        if record["dataset"]["kind"] != "synthetic":
            raise ValueError("Expected a synthetic record.")
        seed = load(directory / "config.resolved.json").seed
    except (OSError, ValueError, ValidationError) as error:
        st.error(f"Cannot load this report. {error}")
        return
    st.caption(f"Cached report · Simulation · seed {seed} · Original settings and timestamp")
    display(record, directory)


def real_data() -> None:
    st.subheader("Open Bandit Dataset")
    left, right = st.columns(2)
    direction = left.selectbox(
        "Evaluation direction",
        ["random_to_bts", "bts_to_random"],
        format_func=lambda name: name.replace("_to_", " → ").upper(),
    )
    releases = {"Official sample · all": ARTIFACTS / "obd"}
    for campaign in ("all", "men", "women"):
        folder = ARTIFACTS / "full-study" / campaign
        if any(folder.glob("*/run.json")):
            releases[f"Full release · {campaign}"] = folder
    selection = right.selectbox("Saved dataset and campaign", list(releases))
    directory = releases[selection] / direction
    path = directory / "run.json"
    if not path.is_file() and selection.startswith("Full"):
        st.info("No saved full-release result for this direction. See docs/FULL_OBD.md.")
        return
    if not path.is_file():
        st.info(
            "No saved result for this direction. Prepare the official sample in data/raw/obd and run the local command below."
        )
        st.markdown(
            "[Official sample and file layout](https://github.com/st-tech/zr-obp/tree/master/obd)"
        )
        st.code(
            "countercheck obd --config configs/obd.yaml --output artifacts/obd", language="bash"
        )
        return
    try:
        record = json.loads(path.read_text())
        view.validate(record)
        if record["dataset"]["kind"] != "obd":
            raise ValueError("Expected a real-data record.")
        if record["dataset"]["name"] != direction or (
            record["dataset"]["cohort"]["campaign"] != selection.split()[-1]
        ):
            raise ValueError("Saved direction or campaign does not match selection.")
    except (OSError, ValueError, ValidationError) as error:
        st.error(f"Cannot read {path.name}. {error}")
        return
    st.caption(
        "Saved evaluation · First recommendation only · Opposite-arm clicks are a noisy benchmark."
    )
    if direction == "random_to_bts":
        st.caption(
            "BTS is an approximate reconstruction from a frozen prior. Intervals condition on this policy table."
        )
    display(record, directory)


st.set_page_config(page_title="CounterCheck", layout="wide")
theme()
st.html(
    '<div class="brand" role="heading" aria-level="1"><strong><i></i>CounterCheck</strong><span>Did the policy actually work?</span></div>'
)
source = st.sidebar.radio(
    "Data source",
    ["Synthetic lab", "Real-data evaluation", "Saved synthetic run", "Study results"],
    key="sources",
)
if source == "Synthetic lab":
    synthetic()
elif source == "Study results":
    report = ROOT / "docs" / "STUDY_RESULTS.md"
    if report.is_file():
        research()
        st.markdown(report.read_text(encoding="utf-8"))
        st.download_button(
            "Download study results",
            report.read_bytes(),
            file_name=report.name,
            mime="text/markdown",
            icon=":material/download:",
            on_click="ignore",
        )
    else:
        st.warning("Study results are unavailable. Restore docs/STUDY_RESULTS.md.")
elif source == "Real-data evaluation":
    real_data()
else:
    saved_synthetic()
