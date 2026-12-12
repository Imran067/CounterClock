import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, KFold
from sklearn.preprocessing import OneHotEncoder

from .config import Config
from .estimators import policy, reduce_predictions, validate
from .storage import sha
from .synthetic import seeds


def predictor(train: pd.DataFrame, c: Config, seed: int):
    m = c.model
    y = train.reward.to_numpy()
    if not np.isin(y, [0, 1]).all():
        raise ValueError("Classifier requires binary rewards")
    if np.unique(y).size == 1:
        prob = (y.sum() + m.constant_smoothing_alpha) / (
            len(y) + m.constant_smoothing_alpha + m.constant_smoothing_beta
        )
        return lambda data, a: np.full(len(data), prob), "smoothed constant"
    if c.mode == "synthetic":

        def features(data, a):
            x = data.x_segment.to_numpy()
            return np.column_stack([a, x, x * a] if m.feature_set == "context_and_action" else [a])
    else:
        columns = [k for k in train if k.startswith("x_") and m.feature_set == "context_and_action"]
        encoder = OneHotEncoder(handle_unknown="ignore")

        def raw(data, a):
            frame = data[columns].astype(str).assign(candidate=a)
            if m.feature_set == "context_and_action" and "item_context" in train.attrs:
                candidates = np.asarray(train.attrs["item_context"])[a]
                for j, column in enumerate(candidates.T):
                    frame[f"item_{j}"] = column
            return frame

        encoder.fit(raw(train, train.action.to_numpy()))

        def features(data, a):
            return encoder.transform(raw(data, a))

    family = m.family
    if family == "lightgbm":
        try:
            from lightgbm import LGBMClassifier
        except (ImportError, OSError):
            family = "logistic fallback"
        else:
            model = LGBMClassifier(
                n_estimators=m.n_estimators,
                max_depth=m.max_depth,
                n_jobs=1,
                verbosity=-1,
                random_state=seed,
            )
    if family != "lightgbm":
        model = LogisticRegression(max_iter=m.max_iter, random_state=seed)
    model.fit(features(train, train.action.to_numpy()), y)

    def predict(data, a):
        matrix = features(data, np.full(len(data), a))
        if family == "lightgbm":
            return model.booster_.predict(matrix, num_threads=1)
        return model.predict_proba(matrix)[:, 1]

    return predict, family


def cross_fit(
    df: pd.DataFrame, target: np.ndarray, reference: np.ndarray | None, c: Config
) -> tuple[pd.DataFrame, list]:
    k = len(target)
    validate(df, k)
    for p in (target, reference):
        if p is not None:
            policy(p, 1, k, c.diagnostics.policy_probability_tolerance)
    if (reference is None) != (c.estimation.reference_kind == "observed_logger"):
        raise ValueError("Reference mode mismatch")
    streams = seeds(c.seed)
    splits = c.model.n_splits
    if "group" in df:
        folds = GroupKFold(splits).split(df, groups=df.group)
    elif c.mode == "obd":
        raise ValueError("Missing time groups")
    else:
        folds = KFold(splits, shuffle=True, random_state=streams["folds"]).split(df)
    pieces, manifest = [], []
    batch = c.resources.batch_size
    for fold, (fit, test) in enumerate(folds):
        train = df.iloc[fit]
        predict, backend = predictor(train, c, streams["model"] + fold)
        manifest.append(
            dict(
                fold=fold,
                model=backend,
                train=len(fit),
                held_out=len(test),
                train_hash=sha(fit.tobytes()),
                held_hash=sha(test.tobytes()),
            )
        )
        for start in range(0, len(test), batch):
            rows = df.iloc[test[start : start + batch]]
            q = np.column_stack([predict(rows, a) for a in range(k)])
            part = reduce_predictions(
                rows, q, target, reference, c.diagnostics.policy_probability_tolerance
            )
            pieces.append(part.assign(fold_id=fold))
    return pd.concat(pieces).loc[df.index], manifest
