import pandas as pd
import pytest
from typer.testing import CliRunner

from countercheck.cli import app
from countercheck.config import load
from countercheck.evaluation import study
from countercheck.experiments import run
from countercheck.storage import read


@pytest.mark.integration
def test_replay_and_corruption(tmp_path):
    c = load("configs/smoke.yaml")
    first = run(c, tmp_path / "first")
    second = run(load(tmp_path / "first/config.resolved.json"), tmp_path / "second")
    for key in ("estimates", "verdict", "sensitivity", "benchmark", "diagnostics", "naive"):
        assert first[key] == second[key]
    assert first["provenance"]["data_identity"] == second["provenance"]["data_identity"]
    with pytest.raises(FileExistsError):
        run(c, tmp_path / "first")
    source = tmp_path / "first/data"
    (source / "logged_before.parquet").write_bytes(b"invalid")
    result = CliRunner().invoke(
        app,
        [
            "evaluate",
            "--config",
            "configs/smoke.yaml",
            "--input",
            str(source),
            "--output",
            str(tmp_path / "third"),
        ],
    )
    assert result.exit_code and "checksum" in str(result.exception)
    assert not (tmp_path / "third/run.json").exists()


@pytest.mark.integration
def test_resume(tmp_path):
    c = load("configs/smoke.yaml")
    assert study(c, tmp_path) == 0
    paths = list(tmp_path.glob("attempts/*/*.json"))
    assert len(paths) == 2
    original = [p.stat().st_mtime_ns for p in paths]
    assert study(c, tmp_path) == 0
    assert original == [p.stat().st_mtime_ns for p in paths]
    assert read(tmp_path / "failures.json") == []
    m = pd.read_csv(tmp_path / "metrics.csv")
    assert set(m.attempted) == {2}
    c.benchmark.seeds = [3]
    with pytest.raises(ValueError):
        study(c, tmp_path)
