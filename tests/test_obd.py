"""Synthetic schema fixtures. No real OBD evidence or downloaded inputs required."""

import hashlib
import json
from pathlib import Path

import jsonschema
import numpy as np
import pandas as pd
import pytest

from countercheck.config import load
from countercheck.obd import PRIOR, MissingPolicy, prepare


@pytest.fixture
def sample(tmp_path):
    c = load("configs/obd.yaml")
    c.obd.data_dir = str(tmp_path)
    c.obd.position = 1
    c.obd.policy_artifact = str(tmp_path / "table.npz")
    c.obd.policy_metadata = str(tmp_path / "table.json")
    c.inference.bootstrap_replicates = 40
    (tmp_path / "source.json").write_text(json.dumps({"sample": "Synthetic adapter fixture"}))
    for arm in ("random", "bts"):
        folder = tmp_path / arm / "all"
        folder.mkdir(parents=True)
        pd.DataFrame({"item_id": [2, 0, 1], "item_feature_0": ["C", "A", "B"]}).to_csv(
            folder / "item_context.csv", index=False
        )
        rows = []
        for i, t in enumerate(pd.date_range("2019-11-24", periods=28, freq="6h")):
            for pos in (1, 2, 3):
                rows.append(
                    dict(
                        timestamp=str(t),
                        item_id=i % 2,
                        position=pos,
                        click=int(i % 5 == int(arm == "random")),
                        propensity_score=1 / 3 if arm == "random" else 0.2 + 0.1 * (i % 2),
                        campaign="all",
                        behavior_policy=arm,
                        user_feature_0="x",
                        user_item_affinity_0=42,
                    )
                )
        pd.DataFrame(rows[::-1]).to_csv(folder / "all.csv", index=False)
    return c


def table(c, probs=None, **kwargs):
    data = Path(c.obd.policy_artifact)
    if probs is None:
        probs = np.array([[0.5, 0.2, 0.3], [0.3, 0.3, 0.4], [0.2, 0.5, 0.3]])
    np.savez(data, policy=probs, check=probs)
    meta = dict(
        item_ids=[0, 1, 2],
        positions=[0, 1, 2],
        campaign="all",
        obp="0.5.7",
        seed=12345,
        simulations=100000,
        check_seed=56,
        prior_sha256=PRIOR,
        created_at="2026-12-12T00:00:00Z",
        artifact_sha256=hashlib.sha256(data.read_bytes()).hexdigest(),
    )
    Path(c.obd.policy_metadata).write_text(json.dumps(meta | kwargs))


def test_both_directions(sample):
    c = sample
    with pytest.raises(MissingPolicy):
        prepare(c, "random_to_bts")
    df, t, b, m, blocks = prepare(c, "bts_to_random")
    np.testing.assert_allclose(t, np.full(3, 1 / 3))
    assert m["support_assessment"] == "partial"
    assert m["absent_target_actions"] == [2]
    assert m["item_context"] == [["A"], ["B"], ["C"]]
    assert m["context_columns"] == ["x_user_feature_0"]
    assert m["notes"][0] == "Synthetic adapter fixture"
    assert df.timestamp.is_monotonic_increasing and df.position.eq(1).all()
    assert df.row_id.iloc[0].endswith("-82") and df.raw_timestamp.iloc[0] == "2019-11-24 00:00:00"
    np.testing.assert_allclose(df.pscore, 0.2 + 0.1 * df.action)
    assert len(np.unique(blocks)) == 28 and b["intervals"][2]["status"] == "available"
    assert m["naive"]["gap"] - m["temporal"]["concurrent_gap"] == pytest.approx(
        m["temporal"]["combined_shift"]
    )
    jsonschema.validate(
        m["feedback_metadata"],
        json.loads(Path("schemas/feedback-metadata.schema.json").read_text()),
    )
    table(c)
    rows, pi, bench, meta, _ = prepare(c, "random_to_bts")
    assert bench["status"] == "approximate" and meta["support_assessment"] == "verified"
    assert bench["target_value"] == pytest.approx(df.reward.mean())
    assert bench["uplift"] == pytest.approx(-b["uplift"])
    assert bench["intervals"][2]["lower"] == pytest.approx(-b["intervals"][2]["upper"])
    np.testing.assert_allclose(rows.pscore, 1 / 3)
    np.testing.assert_allclose(pi, [0.2, 0.3, 0.5])
    assert meta["policy_audit"]["max_abs_error"] < 1e-12
    path = Path(c.obd.data_dir) / "bts/all/all.csv"
    data = pd.read_csv(path)
    data["click"] = 1
    data.to_csv(path, index=False)
    rows2, pi2, bench2, _, _ = prepare(c, "random_to_bts")
    pd.testing.assert_frame_equal(rows, rows2)
    np.testing.assert_array_equal(pi, pi2)
    assert bench2["target_value"] == 1


def test_seeded_cap(sample):
    sample.obd.row_limit_per_arm = 6
    first, _, b, m, _ = prepare(sample, "bts_to_random")
    second, *_ = prepare(sample, "bts_to_random")
    assert len(first) == 6 and m["row_counts"]["bts_eligible"] == 28
    assert first.row_id.tolist() == second.row_id.tolist()
    assert b["intervals"][0]["status"] == "unavailable"
    assert b["intervals"][0]["lower"] is None


@pytest.mark.parametrize(
    "field,value",
    [
        ("propensity_score", 0),
        ("propensity_score", np.nan),
        ("click", 2),
        ("position", 0),
        ("campaign", "women"),
        ("behavior_policy", "random"),
        ("item_id", 3),
    ],
)
def test_reject_invalid_rows(sample, field, value):
    path = Path(sample.obd.data_dir) / "bts/all/all.csv"
    data = pd.read_csv(path)
    data.loc[0, field] = value
    data.to_csv(path, index=False)
    with pytest.raises(ValueError):
        prepare(sample, "bts_to_random")


def test_invalid_window_and_item_map(sample):
    sample.obd.time_start = "2020-01-01"
    with pytest.raises(ValueError, match="time window"):
        prepare(sample, "bts_to_random")
    path = Path(sample.obd.data_dir) / "bts/all/item_context.csv"
    data = pd.read_csv(path)
    data.loc[0, "item_id"] = 6
    data.to_csv(path, index=False)
    with pytest.raises(ValueError, match="item universe"):
        prepare(sample, "bts_to_random")


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(item_ids=[0, 2, 1]),
        dict(campaign="men"),
        dict(positions=[2, 1, 0]),
        dict(prior_sha256="bad"),
        dict(probs=np.full((3, 3), 0.2)),
        dict(probs=np.full((3, 3), np.nan)),
        dict(probs=np.zeros((3, 2))),
    ],
)
def test_reject_invalid_policy(sample, kwargs):
    table(sample, **kwargs)
    with pytest.raises(ValueError):
        prepare(sample, "random_to_bts")
