"""Exploratory factual-propensity prediction. Never used as a target policy."""

import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from countercheck.config import ROOT, load
from countercheck.storage import destination, now, read, save, sha


def lagged(minute, action, prior):
    """Predict every minute from the immediately preceding UTC minute only."""
    if (
        prior.ndim != 1
        or not np.isfinite(prior).all()
        or (prior < 0).any()
        or not np.isclose(prior.sum(), 1, atol=1e-10, rtol=0)
        or minute.shape != action.shape
        or action.ndim != 1
        or not action.size
        or any(x.dtype.kind != "i" for x in (action, minute))
        or action.min() < 0
        or action.max() >= len(prior)
    ):
        raise ValueError("Invalid actions, times or probabilities")
    times, index = np.unique(minute, return_inverse=True)
    counts = np.zeros((len(times), len(prior)))
    np.add.at(counts, (index, action), 1)
    history = np.zeros_like(counts)
    history[1:] = counts[:-1] * (np.diff(times) == 1)[:, None]
    return (history + 10 * prior) / (history.sum(axis=1, keepdims=True) + 10), index


def audit(campaign):
    folder = ROOT / "artifacts/full-study" / campaign
    src = folder / "bts_to_random"
    record = read(src / "run.json")
    hashes = {a["path"]: a["sha256"] for a in record["artifacts"]}
    for name in ("observed.parquet", "config.resolved.json", "audit.json"):
        if sha((src / name).read_bytes()) != hashes[name]:
            raise ValueError("Changed source artifact")
    c = load(src / "config.resolved.json").obd
    audit = read(folder / "random_to_bts/audit.json")["policy_audit"]
    policy = ROOT / c.policy_artifact
    meta = audit["export"]
    source = read(src / "audit.json")
    ids = [int(row["source_id"]) for row in source["action_map"]]
    if (
        record["status"] != "completed"
        or record["dataset"]["name"] != "bts_to_random"
        or c.position != 0
        or c.campaign != campaign
        or meta["campaign"] != campaign
        or meta["item_ids"] != ids
        or sha(policy.read_bytes()) != meta["artifact_sha256"]
    ):
        raise ValueError("Unverified policy or cohort")
    prior = np.load(policy)["policy"][:, 0]
    d = pd.read_parquet(
        src / "observed.parquet", columns=["timestamp", "action", "pscore", "position"]
    )
    if (
        len(d) != source["n_rows"]
        or not d.position.eq(0).all()
        or d.timestamp.isna().any()
        or not d.pscore.between(0, 1, inclusive="right").all()
    ):
        raise ValueError("Invalid first-position data")
    minute = (
        d.timestamp.dt.floor("min").astype("datetime64[ns, UTC]").astype("int64").to_numpy()
        // 60000000000
    )
    actions = d.action.to_numpy()
    predictions, index = lagged(minute, actions, prior)

    def metrics(factual):
        error = np.abs(factual - d.pscore.to_numpy())
        return dict(
            mae=error.mean(),
            maximum=error.max(),
            outside_tolerance=(error > c.policy_match_tolerance_absolute).mean(),
        )

    frozen = metrics(prior[actions])
    np.testing.assert_allclose(frozen["mae"], audit["mean_abs_error"], rtol=0, atol=1e-12)
    return dict(
        cohort=record["dataset"]["cohort"],
        run=record["run_id"],
        source=hashes["observed.parquet"],
        prior=meta["artifact_sha256"],
        actions=ids,
        rows=len(d),
        minutes=len(predictions),
        tolerance=c.policy_match_tolerance_absolute,
        frozen=frozen,
        lagged=metrics(predictions[index, actions]),
    )


if __name__ == "__main__":
    out = ROOT / "artifacts/full-study/history"
    destination(out)
    save(
        out / "spec.json",
        dict(
            started=now(),
            script=sha(Path(__file__).read_bytes()),
            revision=subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
            ).strip(),
            numpy=np.__version__,
            pandas=pd.__version__,
            lag_minutes=1,
            prior_count=10,
        ),
    )
    for campaign in ("all", "men", "women"):
        result = audit(campaign)
        save(out / f"{campaign}.json", result)
        print(campaign, result["rows"], result["frozen"], result["lagged"], flush=True)
