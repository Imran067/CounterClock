import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .config import Config
from .synthetic import generate, seeds


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest(obj) -> str:
    return sha(json.dumps(obj, sort_keys=True, allow_nan=False).encode())


def save(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, allow_nan=False, default=lambda v: v.item()))


def read(path: Path):
    return json.loads(path.read_text())


def destination(path: Path, overwrite: bool = False) -> None:
    path.mkdir(parents=True, exist_ok=True)
    if not overwrite and any(path.iterdir()):
        raise FileExistsError(f"{path} occupied. Choose a new output directory or --overwrite")


def simulate(c: Config, out: Path, overwrite: bool = False) -> None:
    destination(out, overwrite)
    before, after, truth, hidden = generate(c)
    (out / "oracle").mkdir(exist_ok=True)
    save(out / "config.resolved.json", c.model_dump())
    save(out / "oracle/expected_values.json", truth)
    for name, data in [
        ("logged_before", before),
        ("observed_after", after),
        ("oracle/latent_diagnostics", hidden),
    ]:
        data.to_parquet(out / f"{name}.parquet", index=False)
    files = [
        "logged_before.parquet",
        "observed_after.parquet",
        "oracle/expected_values.json",
        "oracle/latent_diagnostics.parquet",
    ]
    save(
        out / "manifest.json",
        dict(
            created_at=now(),
            seeds=seeds(c.seed),
            config_sha256=digest(c.model_dump()),
            rows=[len(before), len(after)],
            files={f: sha((out / f).read_bytes()) for f in files},
        ),
    )
