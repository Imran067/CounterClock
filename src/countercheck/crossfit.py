import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, KFold
from sklearn.preprocessing import OneHotEncoder

from .config import Config
from .estimators import policy, reduce_predictions, validate
from .storage import sha
from .synthetic import seeds


def _context_columns(df: pd.DataFrame, c: Config) -> list[str]:
    if c.model.feature_set != "context_and_action":
        return []
    return [k for k in df if k.startswith("x_")]


def _training_matrix(train, encoder, raw, columns, batch):
    """Fit the same one-hot vocabulary without expanding all hashed strings.

    One example per observed training value is sufficient for OneHotEncoder
    with its default unweighted categories. Candidate item features are fixed
    by action. The complete training set, including repeats, goes to the model.
    """
    representative = ~train.action.duplicated()
    for key in columns:
        representative |= ~train[key].duplicated()
    subset = train.loc[representative]
    encoder.fit(raw(subset, subset.action.to_numpy()))

    # Every training value is known, so each input column contributes one
    # nonzero per row. Allocate once instead of stacking partial matrices.
    width = encoder.n_features_in_
    nnz = len(train) * width
    indices = np.empty(nnz, dtype=np.int32)
    for start in range(0, len(train), batch):
        part = train.iloc[start : start + batch]
        block = encoder.transform(raw(part, part.action.to_numpy()))
        if block.nnz != len(part) * width:
            raise ValueError("Training vocabulary omitted a category")
        indices[start * width : (start + len(part)) * width] = block.indices
    return csr_matrix(
        (np.ones(nnz), indices, np.arange(0, nnz + 1, width, dtype=np.int32)),
        shape=(len(train), sum(map(len, encoder.categories_))),
    )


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
        columns = _context_columns(train, c)
        encoder = OneHotEncoder(handle_unknown="ignore")

        def raw(data, a):
            frame = data[columns].astype(str).assign(candidate=a)
            if m.feature_set == "context_and_action" and "item_context" in train.attrs:
                candidates = np.asarray(train.attrs["item_context"])[a]
                for j, column in enumerate(candidates.T):
                    frame[f"item_{j}"] = column
            return frame

        matrix = _training_matrix(train, encoder, raw, columns, c.resources.batch_size)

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
    if c.mode == "synthetic":
        matrix = features(train, train.action.to_numpy())
    model.fit(matrix, y)

    def predict(data, a):
        matrix = features(data, np.full(len(data), a))
        if family == "lightgbm":
            return model.booster_.predict(matrix, num_threads=1)
        return model.predict_proba(matrix)[:, 1]

    return predict, family


def _context_cache(held, c, predict, k):
    """Share predictions only within this fold and only for identical inputs."""
    columns = _context_columns(held, c)
    if not columns:
        codes = np.zeros(len(held), dtype=np.int32)
        first = np.array([0])
    else:
        codes = held.groupby(columns, sort=False, observed=True, dropna=False).ngroup()
        first = np.flatnonzero(~codes.duplicated())
        codes = codes.to_numpy()
    if len(first) > c.resources.batch_size:
        return None, None
    unique = held.iloc[first]
    return np.column_stack([predict(unique, a) for a in range(k)]), codes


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
    outputs, manifest = {}, []
    inputs = df
    if c.mode == "obd":
        inputs = df[["action", "reward", *_context_columns(df, c)]]
    batch = c.resources.batch_size
    for fold, (fit, test) in enumerate(folds):
        predict, backend = predictor(inputs.iloc[fit], c, streams["model"] + fold)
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
        cache, codes = None, None
        if c.mode == "obd":
            cache, codes = _context_cache(inputs.iloc[test], c, predict, k)
        for start in range(0, len(test), batch):
            positions = test[start : start + batch]
            rows = df.iloc[positions]
            q = (
                cache[codes[start : start + batch]]
                if cache is not None
                else np.column_stack([predict(rows, a) for a in range(k)])
            )
            part = reduce_predictions(
                rows, q, target, reference, c.diagnostics.policy_probability_tolerance
            )
            part["fold_id"] = fold
            if not outputs:
                outputs = {key: np.empty(len(df), dtype=part[key].to_numpy().dtype) for key in part}
            for key in part:
                outputs[key][positions] = part[key].to_numpy()
        del predict
    return pd.DataFrame(outputs, index=df.index, copy=False), manifest
