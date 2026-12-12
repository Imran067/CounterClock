"""Run with isolated OBP 0.5.7 on Linux, CPU. Does not open reward logs."""

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from obp.policy import BernoulliTS
from obp.policy.contextfree import prior_bts_file

ROOT = Path(__file__).resolve().parents[1]


def export(config: Path, overwrite: bool = False) -> None:
    # Reuse the native configuration validator without installing its modern
    # stack into OBP's interpreter. No log data cross this boundary.
    native = ROOT / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    source = "import sys; from countercheck.config import load; print(load(sys.argv[1]).obd.model_dump_json())"
    c = json.loads(
        subprocess.check_output(
            [str(native), "-c", source, str(config.resolve())], cwd=ROOT, text=True
        )
    )
    campaign = c["campaign"]
    out, meta = (ROOT / c[k] for k in ("policy_artifact", "policy_metadata"))
    if out.resolve() == meta.resolve() or out.suffix != ".npz" or meta.suffix != ".json":
        raise ValueError("Separate .npz and .json output paths required")
    if not overwrite and (out.exists() or meta.exists()):
        raise FileExistsError("Existing policy, choose new paths or --overwrite")
    if version("obp") != "0.5.7":
        raise ValueError("Use compat/obp-linux-py310.txt")
    action_ids = None
    for arm in ("bts", "random"):
        frame = pd.read_csv(ROOT / c["data_dir"] / arm / campaign / "item_context.csv")
        ids = sorted(frame.item_id.tolist())
        if ids != list(range(len(ids))) or (action_ids is not None and action_ids != ids):
            raise ValueError("BTS prior requires identical zero-based item IDs")
        action_ids = ids
    n = c["bts_monte_carlo_simulations"]
    seed = c["bts_monte_carlo_seed"]
    second_seed = int(np.random.SeedSequence(seed).spawn(1)[0].generate_state(1)[0])

    def draw(rng: int) -> np.ndarray:
        policy = BernoulliTS(
            n_actions=len(ids),
            len_list=3,
            is_zozotown_prior=True,
            campaign=campaign,
            random_state=rng,
        )
        if not len(policy.alpha) == len(policy.beta) == len(ids):
            raise ValueError("Prior length mismatch")
        table = policy.compute_batch_action_dist(n_rounds=1, n_sim=n)[0]
        np.testing.assert_allclose(table.sum(0), 1, atol=1e-12, rtol=0)
        return table

    primary = draw(seed)
    check = draw(second_seed)
    out.parent.mkdir(exist_ok=True, parents=True)
    meta.parent.mkdir(exist_ok=True, parents=True)
    with out.open("wb") as f:
        np.savez_compressed(f, policy=primary, check=check)
    record = dict(
        campaign=campaign,
        item_ids=ids,
        positions=[0, 1, 2],
        seed=seed,
        check_seed=second_seed,
        simulations=n,
        obp=version("obp"),
        numpy=version("numpy"),
        prior="OBP 0.5.7 prior_bts.yaml, production ZOZOTOWN frozen Monte Carlo approximation",
        prior_sha256=hashlib.sha256(Path(prior_bts_file).read_bytes()).hexdigest(),
        artifact_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        created_at=datetime.now(timezone.utc).isoformat(),
        max_abs_difference=float(abs(primary - check).max()),
    )
    meta.write_text(json.dumps(record, indent=2) + "\n")
    print(meta, record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/obd.yaml")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    export(args.config, args.overwrite)
