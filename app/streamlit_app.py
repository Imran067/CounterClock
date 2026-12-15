"""CounterCheck local dashboard. All inference runs through the application service."""

import json
from pathlib import Path
from uuid import uuid4

import streamlit as st
from jsonschema import ValidationError

from countercheck import reporting as view
from countercheck.config import ROOT, Config, load
from countercheck.experiments import code_hash, run
from countercheck.storage import digest

ARTIFACTS = ROOT / "artifacts"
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
        preset = PRESETS[st.selectbox("Scenario", list(PRESETS))]
        config = load(f"configs/{preset}.yaml").model_dump()
        sim = config["simulation"]
        model = config["model"]

        def control(name: str, label: str, low: float, high: float, step: float) -> None:
            sim[name] = st.slider(label, low, high, sim[name], step, key=f"{preset}_{name}")

        st.caption(
            "Heavy users have higher reward rates. Change their share to shift the population."
        )
        control("p_heavy_before", "Heavy users before · fraction", 0.0, 1.0, 0.05)
        control("p_heavy_after", "Heavy users after · fraction", 0.0, 1.0, 0.05)
        with st.expander("Logging and reward assumptions"):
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
                    key=f"{preset}_omit",
                )
                else "context_and_action"
            )
            config["inference"]["formal_bound"]["enabled"] = (
                config["inference"]["formal_bound"]["enabled"]
                and not sim["hidden_assignment_strength"]
            )
        with st.expander("Sample and seed"):
            n = st.number_input(
                "Rows per period", 100, 50000, sim["n_before"], 100, key=f"{preset}_n"
            )
            sim["n_before"] = sim["n_after"] = n
            config["seed"] = st.number_input("Seed", 0, 2**32 - 1, config["seed"])
        st.caption(
            f"{sim['n_before']:,} rows per period · {config['inference']['bootstrap_replicates']} paired draws"
        )
        if preset == "smoke":
            st.warning("Pipeline check only. The small sample cannot establish coverage.")
    return Config.model_validate(config)


def show_image(directory: Path, name: str) -> None:
    path = directory / "figures" / f"{name}.png"
    if path.is_file():
        st.image(path.read_bytes())


def overview(record: dict, directory: Path) -> None:
    est = record["estimand"]
    d = record["diagnostics"]
    verdict = record["verdict"]
    dr = view.primary(record)
    naive = record["naive"]
    st.subheader(view.VERDICTS[verdict["status"]])
    st.write(
        f"{est['target_policy_id']} versus {est['reference_policy_id'] or 'observed logger'} · "
        f"{est['population']} · {est['time_window']}"
    )
    a, b = st.columns(2)
    a.metric("Naive after − before", view.points(naive["gap"]))
    b.metric("DR target − reference", view.points(dr.get("uplift")))
    st.write(
        f"**Paired DR interval**   {view.bounds(dr)} · "
        f"{verdict['interval_direction'].replace('_', ' ')}"
    )
    st.caption("pp means percentage points. " + view.bootstrap_note(dr))
    for reason in dict.fromkeys(d["warnings"]):
        st.warning(reason)
    for reason in verdict["reasons"]:
        if reason not in d["warnings"]:
            st.caption(reason)
    st.write(f"**Support {d['support_assessment']}** · {view.weight_note(d['target_weights'])}")
    st.caption(" ".join(verdict["assumptions"]))
    st.write("**What changes between periods?**")
    st.write(f"{naive['before_description']} → {naive['after_description']}")
    st.write(
        "The raw change can reflect who was observed or when. DR compares policies on the same source population."
    )
    with st.container(border=True):
        st.markdown("**Evaluation only**")
        st.write(view.benchmark_note(record))
        bmk = record["benchmark"]
        st.caption(" ".join([bmk["cohort_description"], *bmk["limitations"]]))
        if naive["decomposition"]:
            show_image(directory, "composition")
            st.caption(
                "Change the policy first, then the population, then the reward environment. Another order can assign the changes differently."
            )


def methods(record: dict, directory: Path) -> None:
    st.subheader("Estimator comparison")
    st.table(view.comparison(record))
    st.caption(
        "Values are reward probabilities. Effects use percentage points (pp). Intervals share resamples across methods and policies."
    )
    show_image(directory, "estimates")
    st.write(
        "DR combines predictions with weighted residuals. DM relies on the reward model. IPW weights observed outcomes. SNIPW normalizes those weights. Switch-DR can trade bias for stability by dropping large-weight corrections."
    )
    for row in record["estimates"]:
        notes = [row["reason"], *row["limitations"]]
        if any(notes):
            st.caption(view.METHODS[row["method"]] + " · " + " ".join(filter(None, notes)))
    with st.expander("Intervals, thresholds and method settings"):
        st.json(record["estimates"])


def checks(record: dict) -> None:
    d = record["diagnostics"]
    params = view.primary(record).get("parameters", {})
    st.subheader("Overlap and information")
    st.write(
        f"{d['n_rows']:,} observations · {d['n_positive_rewards']:,} positive rewards · "
        f"{record['dataset']['pscore_source'].replace('_', ' ')} propensities"
    )
    st.write(f"Support {d['support_assessment']} · {d['support_reason']}")
    for label in ("target", "reference"):
        w = d[label + "_weights"]
        if w:
            st.write(f"**{label.title()} policy** · {view.weight_note(w)}")
    st.caption(
        "Effective sample size (ESS) describes weight concentration. It cannot certify support. Thresholds are diagnostic rules of thumb."
    )
    with st.expander("Weight tails and diagnostic rules"):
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
        show_image(directory, "sensitivity")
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
    st.subheader("Reproduce this run")
    st.code(view.command(record, directory), language="bash")
    st.caption(
        "The CSV stores probability units. The card and plots display effects in percentage points."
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
    for name, mime in files.items():
        path = directory / name
        if (
            name == "config.resolved.json"
            and not path.exists()
            and record["dataset"]["kind"] == "obd"
        ):
            path = directory.parent / name
        if path.is_file():
            st.download_button(
                f"Download {path.name}", path.read_bytes(), file_name=path.name, mime=mime
            )
    with st.expander("Provenance and configuration"):
        st.json(record["provenance"])
        config = directory / "config.resolved.json"
        if not config.exists() and record["dataset"]["kind"] == "obd":
            config = directory.parent / config.name
        if config.is_file():
            st.json(json.loads(config.read_text()))


def display(record: dict, directory: Path) -> None:
    dataset = record["dataset"]
    st.caption(f"{dataset['name']} · {record['run_id']} · {record['provenance']['created_at']}")
    if dataset["kind"] == "obd":
        st.write(
            f"**{dataset['source_status'].replace('_', ' ')}** · " + " ".join(dataset["notes"])
        )
        st.json(dataset["cohort"])
    for error in record["errors"]:
        st.error(f"{error['message']} {error['remedy']}")
    if record["status"] in {"blocked", "failed"}:
        st.warning("No reliable verdict. Required inputs or computations are unavailable.")
        exports(record, directory)
        return
    overview_tab, methods_tab, evidence_tab, sensitivity_tab, exports_tab = st.tabs(
        ["Overview", "Estimators", "Evidence checks", "Sensitivity", "Exports"]
    )
    with overview_tab:
        overview(record, directory)
    with methods_tab:
        methods(record, directory)
    with evidence_tab:
        checks(record)
    with sensitivity_tab:
        sensitivity(record, directory)
    with exports_tab:
        exports(record, directory)


def synthetic() -> None:
    cfg = settings()
    # The synthetic inputs are generated entirely from this config and versioned code.
    key = digest([cfg.model_dump(), code_hash()])
    state = st.session_state
    cache = state.setdefault("runs", {})
    if st.sidebar.button("Run analysis", type="primary"):
        try:
            cached = key in cache
            if cached:
                result, directory = cache[key]
            else:
                directory = ARTIFACTS / "dashboard" / f"{key[:12]}-{uuid4().hex[:8]}"
                with st.spinner(
                    "Generating logs, fitting reward models and estimating uncertainty…"
                ):
                    result = run(cfg, directory)
                view.validate(result)
                if result["status"] != "completed":
                    raise ValueError(result["errors"])
                cache[key] = result, directory
            state["active"] = key, cfg.seed, cached
        except Exception as exc:
            st.error(f"Analysis {key[:12]} failed. {exc}")
    if "active" not in state:
        st.subheader("Ready to run")
        st.write(
            "Compare two policies on the before population, then inspect how a changing population affects the raw after-minus-before gap."
        )
        sim = cfg.simulation
        with st.container(border=True):
            st.markdown("**Configured scenario**")
            a, b = st.columns(2)
            a.metric("Reference · chance of action 1", view.rate(sim.reference_action1_probability))
            b.metric("Target · chance of action 1", view.rate(sim.target_action1_probability))
            st.caption(
                f"Heavy users account for {sim.p_heavy_before:.0%} of the before population and {sim.p_heavy_after:.0%} of the after population."
            )
        st.info(
            "Select Run analysis in the sidebar. You can change the assumptions without starting a new fit."
        )
        return
    selected, seed, cached = state["active"]
    if selected != key:
        st.warning("Settings changed; run again to update results.")
    st.caption(f"{'Cached' if cached else 'Computed'} · seed {seed}")
    display(*cache[selected])


def saved_synthetic() -> None:
    st.subheader("Saved synthetic run")
    directories = sorted(
        path.parent
        for pattern in ("*/run.json", "*/evaluation/run.json", "dashboard/*/run.json")
        for path in ARTIFACTS.glob(pattern)
        if path.resolve().is_relative_to(ARTIFACTS.resolve())
    )
    if not directories:
        st.info("No synthetic reports saved yet. Run the synthetic lab to create one.")
        return
    directory = st.selectbox(
        "Local report", directories, format_func=lambda p: str(p.relative_to(ARTIFACTS))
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
    st.caption(f"Cached report · seed {seed} · Original settings and timestamp")
    display(record, directory)


def real_data() -> None:
    st.subheader("Open Bandit Dataset")
    direction = st.selectbox(
        "Evaluation direction",
        ["random_to_bts", "bts_to_random"],
        format_func=lambda name: name.replace("_to_", " → ").upper(),
    )
    releases = {"Official sample · all": ARTIFACTS / "obd"}
    for campaign in ("all", "men", "women"):
        folder = ARTIFACTS / "full-study" / campaign
        if any(folder.glob("*/run.json")):
            releases[f"Full release · {campaign}"] = folder
    selection = st.selectbox("Saved dataset and campaign", list(releases))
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
    st.caption("Saved evaluation · Retrospective comparison at one recommendation position.")
    if direction == "random_to_bts":
        st.caption(
            "BTS is an approximate reconstruction from a frozen prior. Intervals condition on this policy table."
        )
    display(record, directory)


st.set_page_config(page_title="CounterCheck", layout="wide")
st.title("CounterCheck")
st.markdown("**Did the policy actually work?**")
source = st.sidebar.radio(
    "Data source", ["Synthetic lab", "Real-data evaluation", "Saved synthetic run", "Study results"]
)
if source == "Synthetic lab":
    synthetic()
elif source == "Study results":
    report = ROOT / "docs" / "STUDY_RESULTS.md"
    if report.is_file():
        st.markdown(report.read_text(encoding="utf-8"))
        st.download_button(
            "Download study results",
            report.read_bytes(),
            file_name=report.name,
            mime="text/markdown",
        )
    else:
        st.warning("Study results are unavailable. Restore docs/STUDY_RESULTS.md.")
elif source == "Real-data evaluation":
    real_data()
else:
    saved_synthetic()
