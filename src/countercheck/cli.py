from pathlib import Path
from typing import Annotated

import typer

from . import experiments, storage
from .config import load

app = typer.Typer(pretty_exceptions_enable=False)
OptionPath = Annotated[Path, typer.Option()]


@app.command()
def simulate(config: OptionPath, output: OptionPath, overwrite: bool = False):
    storage.simulate(load(config), output, overwrite)


@app.command()
def evaluate(config: OptionPath, input: OptionPath, output: OptionPath, overwrite: bool = False):
    experiments.evaluate(load(config), input, output, overwrite)


@app.command()
def run(config: OptionPath, output: OptionPath, overwrite: bool = False):
    experiments.run(load(config), output, overwrite)


@app.command()
def report(input: OptionPath):
    from .reporting import render

    render(storage.read(input / "run.json"), input)


if __name__ == "__main__":
    app()
