"""Exploratory completion of partial BTS probability vectors from the previous minute."""

import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from bts_history import lagged

from countercheck.config import ROOT, load
from countercheck.storage import destination, now, read, save, sha


def complete(minute, action, pscore, prior):
    _, index = lagged(minute, action, prior)
    if (
        pscore.shape != action.shape
        or not ((pscore > 0) & (pscore <= 1)).all()
        or (prior <= 0).any()
    ):
        raise ValueError("Invalid probabilities")
    times = np.unique(minute)
    counts = np.zeros((len(times), len(prior)))
    total = np.zeros_like(counts)
    np.add.at(counts, (index, action), 1)
    np.add.at(total, (index, action), pscore)
    seen = counts > 0
    observed = np.divide(total, counts, out=np.zeros_like(total), where=seen)
    missing = (~seen) * prior
    mass = missing.sum(axis=1, keepdims=True)
    residual = np.maximum(0.0, 1 - observed.sum(axis=1, keepdims=True))
    completed = observed + residual * missing / np.where(mass > 0, mass, 1.0)
    completed /= completed.sum(axis=1, keepdims=True)
    forecast = np.broadcast_to(prior, counts.shape).copy()
    adjacent = np.flatnonzero(np.diff(times) == 1)
    forecast[adjacent + 1] = completed[adjacent]
    return forecast, index


def evaluate(campaign):
    base = ROOT / "artifacts/full-study"
    previous = read(base / "history" / f"{campaign}.json")
    src = base / campaign / "bts_to_random"
    data = src / "observed.parquet"
    policy = ROOT / load(src / "config.resolved.json").obd.policy_artifact
    if (
        sha(data.read_bytes()) != previous["source"]
        or sha(policy.read_bytes()) != previous["prior"]
    ):
        raise ValueError("Changed inputs")
    d = pd.read_parquet(data, columns=["timestamp", "action", "pscore"])
    minute = (
        d.timestamp.dt.floor("min").astype("datetime64[ns, UTC]").astype("int64").to_numpy()
        // 60000000000
    )
    actions = d.action.to_numpy()
    p = d.pscore.to_numpy()
    forecast, index = complete(minute, actions, p, np.load(policy)["policy"][:, 0])
    err = abs(forecast[index, actions] - p)
    previous["completion"] = dict(
        mae=err.mean(),
        maximum=err.max(),
        outside_tolerance=(err > previous["tolerance"]).mean(),
        minutes_with_zeros=int((forecast == 0).any(axis=1).sum()),
    )
    return previous


if __name__ == "__main__":
    dest = ROOT / "artifacts/full-study/completion"
    destination(dest)
    save(
        dest / "spec.json",
        dict(
            started=now(),
            scripts={
                f: sha((Path(__file__).parent / f).read_bytes())
                for f in ["bts_completion.py", "bts_history.py"]
            },
            revision=subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
            ).strip(),
            numpy=np.__version__,
            pandas=pd.__version__,
        ),
    )
    for campaign in ("all", "men", "women"):
        row = evaluate(campaign)
        save(dest / f"{campaign}.json", row)
        print(campaign, row["minutes"], row["completion"])
