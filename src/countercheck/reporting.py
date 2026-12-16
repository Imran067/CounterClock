"""Render a validated result without fitting, resampling or revising its verdict."""

import base64
import csv
import json
import shlex
from html import escape
from pathlib import Path

from jsonschema import Draft202012Validator
from matplotlib.figure import Figure

from .config import ROOT
from .estimate_rows import display_estimates

_SCHEMA = Draft202012Validator(json.loads((ROOT / "schemas/run-result.schema.json").read_text()))
VERDICTS = {
    "improved": "Evidence of improvement",
    "harmed": "Evidence of harm",
    "inconclusive": "Inconclusive",
    "no_verdict": "No reliable verdict",
}
METHODS = {
    "dm": "DM",
    "ipw": "IPW",
    "snipw": "SNIPW",
    "dr": "DR · primary",
    "switch_dr": "Switch-DR",
    "replay": "Replay",
}
TEAL = "#2DD4BF"
NAVY = "#60A5FA"
RUST = "#FBBF24"


def validate(record: dict) -> None:
    json.dumps(record, allow_nan=False)
    _SCHEMA.validate(record)
    methods = [row["method"] for row in record["estimates"]]
    if len(set(methods)) != len(methods) or (
        record["status"] == "completed" and "dr" not in methods
    ):
        raise ValueError(
            "Expected distinct estimators and a primary DR estimate on completed runs."
        )


def primary(record: dict) -> dict:
    return next((e for e in record["estimates"] if e["method"] == "dr"), {})


def points(number: float | None) -> str:
    return "Unavailable" if number is None else f"{100 * number:+.2f} pp"


def rate(number: float | None) -> str:
    return "Unavailable" if number is None else f"{100 * number:.3f}%"


def interval(row: dict, quantity: str = "uplift") -> dict:
    return next((i for i in row.get("intervals", []) if i["target_quantity"] == quantity), {})


def bounds(row: dict, quantity: str = "uplift") -> str:
    i = interval(row, quantity)
    if i.get("status") != "available":
        return "Unavailable"
    fmt = points if quantity == "uplift" else rate
    level = i["confidence_level"]
    label = f"{level * 100:g}% " if level is not None else ""
    return f"{label}[{fmt(i['lower'])}, {fmt(i['upper'])}]"


def bootstrap_note(row: dict) -> str:
    i = interval(row)
    if not i:
        return "Paired bootstrap unavailable."
    mode = i.get("nuisance_mode")
    detail = {
        "fixed_nuisance": "Approximate. Fitted predictions and policies held fixed.",
        "refit_pipeline": "Nuisance models refitted for each draw.",
    }.get(mode, "")
    unit = (i.get("resampling_unit") or "unknown unit").replace("_", " ")
    return (
        f"Paired {i['kind'].replace('_', ' ')} · {unit} · "
        f"{i.get('n_valid_replicates', 0)}/{i.get('n_replicates', 0)} valid draws. {detail} "
        + " ".join(
            item
            for item in i["limitations"]
            if item != "Approximate paired percentiles, predictions and policies held fixed."
        )
    )


def tipping(sensitivity: dict) -> str:
    tip = sensitivity["tipping"]
    match tip["status"]:
        case "crossed":
            lo, hi = tip["bracket"]
            return f"First crossing for {tip['direction']} between Λ = {lo:g} and {hi:g}."
        case "beyond_grid":
            return f"Tipping level for {tip['direction']} greater than {sensitivity['bounds'][-1]['lambda']:g}."
        case "nominal_not_established":
            return "No directional claim established at Λ = 1."
        case "not_supported":
            return "Not supported for this multi-action setting."
        case _:
            return "Tipping level unavailable."


def benchmark_note(record: dict) -> str:
    b = record["benchmark"]
    if b["kind"] == "empirical_on_policy":
        return (
            f"Observed on-policy reference · {b['status']} · "
            f"{rate(b['target_value'])} {bounds(b, 'target_value')}. "
            "The opposite arm has sampling error."
        )
    if b["kind"] == "unavailable":
        return "No benchmark available."
    label = (
        "Exact population" if b["kind"] == "synthetic_population_oracle" else "Sample-conditional"
    )
    return f"{label} effect · {points(b['uplift'])}. Simulator evidence for evaluation only."


def weight_note(weights: dict | None) -> str:
    if not weights or weights["ess"] is None:
        return "Weight diagnostics unavailable"
    return f"ESS {weights['ess']:,.1f} · maximum weight {weights['max_weight']:.3g}"


def command(record: dict, output: Path) -> str:
    directory = output.resolve()
    if directory.is_relative_to(ROOT):
        directory = directory.relative_to(ROOT)
    cfg = directory / "config.resolved.json"
    if record["dataset"]["kind"] == "obd" and not (output / cfg.name).exists():
        cfg = directory.parent / cfg.name
    destination = directory.with_name(directory.name + "-replay")
    args = ["--config", str(cfg), "--output", str(destination)]
    if record["dataset"]["kind"] == "obd":
        return shlex.join(["countercheck", "obd", *args])
    return shlex.join(["countercheck", "run", *args])


def comparison(record: dict) -> list[dict]:
    return [
        {
            "Estimator": METHODS[e["method"]],
            "Target": rate(e["target_value"]),
            "Reference": rate(e["reference_value"]),
            "Effect": points(e["uplift"]),
            "Paired interval": bounds(e),
            "Status": e["status"],
        }
        for e in display_estimates(record)
    ]


def _export_csv(record: dict, path: Path) -> None:
    fields = ["method", "status", "target_value", "reference_value", "uplift", "reason"]
    quantities = ["target_value", "reference_value", "uplift"]
    metadata = ["lower", "upper", "confidence_level", "status", "n_valid_replicates"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fields + [f"{q}_{k}" for q in quantities for k in metadata])
        writer.writeheader()
        for e in record["estimates"]:
            row = {k: e[k] for k in fields}
            for quantity in quantities:
                for key in metadata:
                    row[f"{quantity}_{key}"] = interval(e, quantity).get(key)
            writer.writerow(row)


def _axes(fig: Figure):
    fig.set_facecolor("#131C29")
    ax = fig.subplots()
    ax.set_facecolor("#131C29")
    ax.tick_params(colors="#D8E3F0", labelsize=10)
    for axis in (ax.xaxis, ax.yaxis):
        axis.label.set_color("#F1F5F9")
    for edge in ax.spines.values():
        edge.set_visible(False)
    ax.grid(axis="x", color="#263548")
    ax.set_axisbelow(True)
    return ax


def _plots(record: dict):
    rows = [e for e in record["estimates"] if e["uplift"] is not None]
    if rows:
        fig = Figure(figsize=(7.2, 3.2), layout="constrained")
        ax = _axes(fig)
        ax.axvline(0, color="0.55", linestyle="--")
        for j, e in enumerate(rows):
            c = TEAL if e["method"] == "dr" else NAVY
            i = interval(e)
            if i.get("status") == "available":
                ax.hlines(j, 100 * i["lower"], 100 * i["upper"], color=c, lw=2)
            ax.plot(100 * e["uplift"], j, "o", color=c)
        ax.set_yticks(range(len(rows)), [METHODS[e["method"]] for e in rows])
        ax.invert_yaxis()
        ax.set_xlabel("Target minus reference (percentage points)")
        ax.set_title("Policy effects with paired intervals where available", loc="left", color=NAVY)
        yield "estimates", fig
    d = record["naive"]["decomposition"]
    if d:
        fig = Figure(figsize=(7.2, 2.7), layout="constrained")
        ax = _axes(fig)
        values = [d[k] * 100 for k in ("policy", "composition", "drift")]
        bars = ax.barh(
            ["1   Policy", "2   Population mix", "3   Reward drift"],
            values,
            color=[TEAL, NAVY, RUST],
            height=0.55,
        )
        ax.bar_label(bars, fmt="%+.2f", padding=5, color="#F1F5F9")
        ax.margins(x=0.23)
        ax.axvline(0, color="0.5", lw=1)
        ax.invert_yaxis()
        ax.set_xlabel("Contribution to expected gap (percentage points)")
        ax.set_title("Ordered decomposition · simulator expectations", loc="left", color=NAVY)
        yield "composition", fig
    series = record["sensitivity"]["bounds"]
    if series:
        fig = Figure(figsize=(7.2, 3.4), layout="constrained")
        ax = _axes(fig)
        x = [v["lambda"] for v in series]
        lo = [v["lower_uplift"] * 100 for v in series]
        hi = [v["upper_uplift"] * 100 for v in series]
        ax.axhline(0, color="0.55", linestyle="--")
        ax.fill_between(x, lo, hi, color=TEAL, alpha=0.12)
        ax.plot(x, lo, "o-", color=TEAL, label="Lower")
        ax.plot(x, hi, "s-", color=NAVY, label="Upper")
        ax.set_ylabel("Normalized uplift (pp)")
        ax.set_xlabel("Λ · allowed odds distortion")
        ax.set_title("Empirical sensitivity range · no sampling adjustment", loc="left", color=NAVY)
        ax.legend(facecolor="#131C29", labelcolor="#F1F5F9")
        yield "sensitivity", fig


def _html(record: dict, output: Path, images: list[str]) -> str:
    dataset, estimand, verdict = (record[k] for k in ("dataset", "estimand", "verdict"))
    tone = {
        "harmed": "#FB7185",
        "improved": "#34D399",
        "inconclusive": "#FBBF24",
        "no_verdict": "#C4B5FD",
    }[verdict["status"]]
    p, d, s = (record[k] for k in ("provenance", "diagnostics", "sensitivity"))
    naive = record["naive"]
    dr = primary(record)
    estimates = comparison(record)
    replay_note = (
        "Replay requires a uniform logger and deterministic target."
        if any(e["method"] == "replay" for e in display_estimates(record))
        else ""
    )
    table = ""
    if estimates:
        header = "".join(f"<th>{escape(k)}</th>" for k in estimates[0])
        body = "".join(
            "<tr>" + "".join(f"<td>{escape(v)}</td>" for v in e.values()) + "</tr>"
            for e in estimates
        )
        table = f"<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>"
    notes = list(
        dict.fromkeys(verdict["reasons"] + d["warnings"] + record["benchmark"]["limitations"])
    )
    errors = "".join(
        f"<p>{escape(e['message'])} {escape(e['remedy'])}</p>" for e in record["errors"]
    )
    params = dr.get("parameters", {})
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CounterCheck · {escape(dataset["name"])}</title>
<style>
body{{font:16px/1.45 system-ui;color:#F1F5F9;background:#090D14;max-width:55rem;margin:auto;padding:1.25rem;overflow-wrap:anywhere}}
h1,h2,h3,p{{margin:.45rem 0}} h2{{color:{TEAL}}} main h2{{color:{tone}}}
section{{display:flex;gap:1rem;flex-wrap:wrap;background:#131C29;padding:1rem}}
section div{{flex:1 1 10rem}} strong{{display:block;font-size:1.45em}}
table{{width:100%;border-collapse:collapse;font-size:.88em}}
th,td{{padding:.35em;border-bottom:1px solid #344860;text-align:left}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere}}img{{max-width:100%;display:block;margin:1em auto}}
@media print{{body{{font-size:10pt;padding:0;background:white;color:#102238}}section{{background:#eee}}main h2,h2{{color:#00685e}} article{{break-before:page}}img{{max-width:80%;break-inside:avoid}}}}
@media(max-width:580px){{table{{font-size:11px;table-layout:fixed}}}}
</style>
<main><b>CounterCheck · {escape(dataset["name"])} · {escape(record["status"])}</b>
<h1>Did the policy actually work?</h1>
<p>{escape(estimand["target_policy_id"])} versus {escape(estimand["reference_policy_id"] or "observed logger")}
 · {escape(estimand["population"])} · {escape(estimand["time_window"])}</p>
<h2>{VERDICTS[verdict["status"]]}</h2>{errors}
<section><div>Naive after − before<strong>{points(naive["gap"])}</strong></div>
<div>DR policy effect<strong>{points(dr.get("uplift"))}</strong></div>
<div>Paired interval<strong>{bounds(dr)}</strong></div></section>
<p>Effects in percentage points (pp). Policy values are reward probabilities.</p>
<p>{escape(naive["before_description"])} → {escape(naive["after_description"])}</p>
<p>{escape(bootstrap_note(dr))}</p><p>{escape(benchmark_note(record))}</p>
<p><b>Support {escape(d["support_assessment"])}</b> · {d["n_rows"]:,} rows · {d["n_positive_rewards"]:,} positive rewards
 · {weight_note(d["target_weights"])}. {escape(d["support_reason"])}</p>
<p>{escape(" ".join(notes))}</p>
<p><b>Sensitivity · {s["status"]}</b> {tipping(s)} Empirical ranges exclude sampling uncertainty.</p>
{table}
<p><b>Assumptions</b> · {escape(" ".join(verdict["assumptions"]))}</p>
<small>{escape(record["run_id"])} · {escape(p["created_at"])} · {escape(p["code_identity"])}</small>
<pre>{escape(command(record, output))}</pre></main>
<article><h2>Methods and evidence</h2>
<p>{escape(estimand["description"])} {escape(" ".join(dataset["notes"]))}</p>
<p>{escape(record["benchmark"]["cohort_description"])}</p>
<p>Binary globally normalized MSM where supported. Λ = 1 uses nominal propensities.
Larger Λ permits more odds distortion. The nominal estimate may differ from DR.
{escape(" ".join(s["limitations"]))}</p>
<p>Switch-DR can introduce bias when it omits residual corrections. {replay_note}
Values and intervals remain unclipped.</p>
{"".join(images)}
<h3>Primary settings and diagnostic thresholds</h3>
<pre>{escape(json.dumps([params, d["thresholds"]], indent=2, ensure_ascii=False))}</pre>
<h3>Provenance</h3><pre>{escape(json.dumps(p, indent=2, ensure_ascii=False))}</pre></article></html>"""


def render(record: dict, output: Path) -> None:
    """Write raw probabilities to CSV, and human-readable units to figures and HTML."""
    validate(record)
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    _export_csv(record, output / "comparison.csv")
    images = []
    for name, fig in _plots(record):
        path = figures / f"{name}.png"
        fig.savefig(path, dpi=300)
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        images.append(
            f'<img alt="{name} in percentage points" src="data:image/png;base64,{encoded}">'
        )
    (output / "verdict.html").write_text(_html(record, output, images), encoding="utf-8")
