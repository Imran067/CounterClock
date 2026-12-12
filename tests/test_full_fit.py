"""Full OBD optimization checks using deterministic synthetic log-shaped inputs."""

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import OneHotEncoder

from countercheck.config import load
from countercheck.crossfit import cross_fit


@pytest.mark.parametrize("batch", [2, 16])
@pytest.mark.parametrize("action_only", [True, False])
def test_compact_crossfit_matches_naive_one_hot(batch, action_only):
    # All folds have repeated contexts, an unseen category and a held-out action.
    cfg = load("configs/obd.yaml")
    cfg.model.family = "logistic"
    if action_only:
        cfg.model.feature_set = "action_only"
    cfg.resources.batch_size = batch
    n = 36
    df = pd.DataFrame(
        {
            "group": np.repeat([0, 1, 2], 12),
            "row_id": np.arange(n)[::-1],
            "action": np.repeat([0, 1, 2], 12).astype("int16"),
            "reward": np.tile([0, 1, 0, 0, 1, 0], 6).astype("int8"),
            "pscore": np.full(n, 1 / 3),
            "x_region": pd.Categorical(np.repeat(["a", "b", "c"], 12)),
            "x_device": pd.Categorical(np.tile(["z", "b", "a", "a"], 9)),
        },
        index=np.arange(100, 100 + n),
    )
    df.attrs["item_context"] = [["one"], ["two"], ["one"]]
    pi = np.array([0.2, 0.5, 0.3])
    predictions, _ = cross_fit(df, pi, None, cfg)

    def features(rows, a):
        values = pd.DataFrame({"a": a}, index=rows.index)
        if not action_only:
            values["region"] = rows.x_region.astype(str)
            values["device"] = rows.x_device.astype(str)
            values["item"] = np.array(["one", "two", "one"])[a]
        return values

    np.testing.assert_array_equal(predictions.row_id, df.row_id)
    for fold, (fit, test) in enumerate(GroupKFold(3).split(df, groups=df.group)):
        train, held = df.iloc[fit], df.iloc[test]
        encoder = OneHotEncoder(handle_unknown="ignore")
        x = encoder.fit_transform(features(train, train.action.to_numpy()))
        model = LogisticRegression(max_iter=cfg.model.max_iter).fit(x, train.reward)
        q = np.column_stack(
            [model.predict_proba(encoder.transform(features(held, a)))[:, 1] for a in range(3)]
        )
        result = predictions.loc[held.index]
        assert (result.fold_id == fold).all()
        np.testing.assert_allclose(
            result.q_factual, q[np.arange(len(held)), held.action], atol=1e-14
        )
        np.testing.assert_allclose(result.q_target, q @ pi, atol=1e-14)
