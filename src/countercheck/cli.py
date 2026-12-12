from pathlib import Path
from typing import Annotated

import pandas as pd
import typer

from . import storage
from .config import load

app = typer.Typer(pretty_exceptions_enable=False)


@app.command()
def simulate(config: Annotated[Path, typer.Option()], output: Annotated[Path, typer.Option()], overwrite: bool = False):
    storage.simulate(load(config), output, overwrite)


@app.command()
def evaluate(
    config: Annotated[Path, typer.Option()],
    input: Annotated[Path, typer.Option()],
    output: Annotated[Path, typer.Option()],
    overwrite: bool = False,
):
    c = load(config)
    storage.destination(output, overwrite)
    df = pd.read_parquet(input / "logged_before.parquet")
    after = pd.read_parquet(input / "observed_after.parquet")

    def ipw(p):
        return (((1 - df.action) * (1 - p) + df.action * p) * df.reward / df.pscore).mean()

    s = c.simulation
    row = dict(
        target=ipw(s.target_action1_probability),
        reference=ipw(s.reference_action1_probability),
        naive=after.reward.mean() - df.reward.mean()
        if storage.read(input / "oracle/expected_values.json")["decomposition"]
        else None,
    )
    row["uplift"] = row["target"] - row["reference"]
    storage.save(output / "ipw.json", row)
    report(output)


@app.command()
def report(input: Annotated[Path, typer.Option()]):
    table = pd.DataFrame([storage.read(input / "ipw.json")])
    table.to_csv(input / "comparison.csv", index=False)
    (input / "verdict.html").write_text(
        "Before population IPW, probability units" + table.to_html()
    )
