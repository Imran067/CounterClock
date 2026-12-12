"""Finite population integration and independent period draws."""

import numpy as np
import pandas as pd
from scipy.special import expit, logit

from .config import Config


def seeds(seed: int) -> dict[str, int]:
    names = "x u action reward after_x after_u after_action after_reward folds model bootstrap policy".split()
    return {
        name: int(seq.generate_state(1)[0])
        for name, seq in zip(names, np.random.SeedSequence(seed).spawn(len(names)), strict=True)
    }


def generate(c: Config) -> tuple[pd.DataFrame, pd.DataFrame, dict, pd.DataFrame]:
    s = c.simulation
    if s is None:
        raise ValueError("Requires synthetic config")
    streams = seeds(c.seed)
    x, u = np.indices((2, 2))
    e = expit(
        logit(s.logger_action1_probability)
        + s.overlap_strength * (2 * x - 1)
        + s.hidden_assignment_strength * (2 * u - 1)
    )
    if not ((e > 0) & (e < 1)).all():
        raise ValueError("Logger support violated")
    nominal = e.mean(1)
    base = logit(np.array(s.q_base) * s.reward_scale)[:, None, :] + s.hidden_outcome_strength * (
        2 * u[:, :, None] - 1
    )
    q0, q1 = expit(base), expit(base + s.drift_log_odds_after)
    t, r = s.target_action1_probability, s.reference_action1_probability

    def sample(n, mix, q, prefix):
        def draw(key, p):
            return (np.random.default_rng(streams[prefix + key]).random(n) < p).astype(int)

        segment, latent = draw("x", mix), draw("u", 0.5)
        true = t if prefix else e[segment, latent]
        a = draw("action", true)
        prob = t if prefix else nominal[segment]
        data = pd.DataFrame(
            dict(
                row_id=np.arange(n).astype(str),
                x_segment=segment,
                action=a,
                reward=draw("reward", q[segment, latent, a]).astype(float),
                pscore=np.where(a, prob, 1 - prob),
            )
        )
        return data, pd.DataFrame(dict(row_id=data.row_id, true_pscore=np.where(a, true, 1 - true)))

    b, a = s.p_heavy_before, s.p_heavy_after
    before, hidden = sample(s.n_before, b, q0, "")
    after, _ = sample(s.n_after, a, q1, "after_")

    def value(mix, p, q):
        return float(np.array([1 - mix, mix]) @ q.mean(1) @ [1 - p, p])

    ref, target, moved, end = value(b, r, q0), value(b, t, q0), value(a, t, q0), value(a, t, q1)
    matched = (
        not (s.overlap_strength or s.hidden_assignment_strength)
        and s.logger_action1_probability == r
    )
    distortion = abs(logit(e) - logit(nominal[:, None]))
    truth = dict(
        target_value=target,
        reference_value=ref,
        uplift=target - ref,
        after_target_value=end,
        naive_gap=end - ref if matched else None,
        decomposition=dict(
            order="policy, composition, drift",
            basis="exact population expectation",
            policy=target - ref,
            composition=moved - target,
            drift=end - moved,
        )
        if matched
        else None,
        lambda_true=float(np.exp(distortion[np.array([1 - b, b]) > 0].max())),
        population=[1 - b, b],
        latent=[0.5, 0.5],
        logger=e.tolist(),
        before=q0.tolist(),
        after=q1.tolist(),
    )
    return before, after, truth, hidden
