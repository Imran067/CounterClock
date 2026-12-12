from pathlib import Path
from typing import Annotated, Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, PositiveFloat, PositiveInt, model_validator

ROOT = Path(__file__).resolve().parents[2]
Prob = Annotated[float, Field(ge=0, le=1)]
Open = Annotated[float, Field(gt=0, lt=1)]
Seed = Annotated[int, Field(ge=0)]
Strength = Annotated[float, Field(ge=-12, le=12)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Simulation(Strict):
    n_before: PositiveInt
    n_after: PositiveInt
    p_heavy_before: Prob
    p_heavy_after: Prob
    q_base: list[list[Open]]
    reward_scale: PositiveFloat
    logger_action1_probability: Open
    reference_action1_probability: Prob
    target_action1_probability: Prob
    overlap_strength: Strength
    hidden_assignment_strength: Strength
    hidden_outcome_strength: Strength
    drift_log_odds_after: Strength


class Model(Strict):
    family: Literal["lightgbm", "logistic"]
    feature_set: Literal["context_and_action", "action_only"]
    n_splits: int = Field(ge=2)
    fold_strategy: Literal["iid", "grouped_time"]
    group_frequency: Literal["1D"] | None
    constant_smoothing_alpha: PositiveFloat
    constant_smoothing_beta: PositiveFloat
    fallback_family: Literal["logistic"]
    max_iter: PositiveInt
    n_estimators: PositiveInt
    max_depth: PositiveInt


class Estimation(Strict):
    primary: Literal["dr"]
    methods: list[Literal["dm", "ipw", "snipw", "dr", "switch_dr", "replay"]]
    switch_tau: float = Field(ge=0)
    reference_kind: Literal["fixed_policy", "observed_logger"]


class Bound(Strict):
    enabled: bool
    method: Literal["truncated_empirical_bernstein"]
    cap: PositiveFloat
    delta: Open


class Inference(Strict):
    bootstrap_replicates: PositiveInt
    confidence_level: Open
    method: Literal["percentile"]
    nuisance_mode: Literal["fixed_nuisance", "refit_pipeline"]
    resampling_unit: Literal["iid_rows", "time_blocks"]
    block_duration: Literal["6h"] | None
    minimum_blocks: PositiveInt
    minimum_valid_fraction: float = Field(gt=0, le=1)
    quantile_method: Literal["linear"]
    formal_bound: Bound


class Diagnostics(Strict):
    min_ess: PositiveFloat
    min_ess_ratio: Prob
    max_weight_share: Prob
    min_positive_rewards: Seed
    policy_probability_tolerance: float = Field(gt=0, le=1e-5)


class Sensitivity(Strict):
    enabled: bool
    method: Literal["binary_box_msm"]
    lambda_grid: list[float]
    direction: Literal["auto_from_nominal"]
    refine_tipping: Literal[False]


class Resources(Strict):
    batch_size: PositiveInt
    n_jobs: Literal[1]
    model_threads: Literal[1]


class Benchmark(Strict):
    seeds: list[Seed]
    scenario_files: list[str]
    purpose: Literal["final_study", "pipeline_smoke_only"]


class OBD(Strict):
    data_dir: str
    campaign: Literal["all", "men", "women"]
    position: Seed
    position_mapping: Literal["validate_global_from_source"]
    directions: list[Literal["random_to_bts", "bts_to_random"]]
    row_limit_per_arm: PositiveInt | None
    policy_artifact: str
    policy_metadata: str
    time_start: str | None
    time_end: str | None
    time_window_rule: Literal["common_intersection_before_outcome_inspection"]
    time_split_fraction: Open
    row_selection: Literal["seeded_uniform_within_common_window", "all_eligible_indexed"]
    allow_download: Literal[False]
    bts_monte_carlo_simulations: PositiveInt
    bts_monte_carlo_seed: Seed
    policy_match_tolerance_absolute: Prob
    require_policy_match_for_unqualified_benchmark: Literal[True]


class Config(Strict):
    schema_version: Literal["1.0"]
    name: str = Field(min_length=1)
    mode: Literal["synthetic", "obd"]
    seed: Seed
    simulation: Simulation | None = None
    benchmark: Benchmark | None = None
    obd: OBD | None = None
    model: Model
    estimation: Estimation
    inference: Inference
    diagnostics: Diagnostics
    sensitivity: Sensitivity
    resources: Resources

    @model_validator(mode="after")
    def consistent(self) -> Self:
        s, b, o, m, i = self.simulation, self.benchmark, self.obd, self.model, self.inference
        synthetic = self.mode == "synthetic"
        if (
            bool(s),
            bool(b),
            bool(o),
            self.estimation.reference_kind == "fixed_policy",
            m.fold_strategy == "iid",
            m.group_frequency is None,
            i.resampling_unit == "iid_rows",
            i.block_duration is None,
        ) != (synthetic, synthetic, not synthetic, *([synthetic] * 5)):
            raise ValueError("Inconsistent data, reference, fold or resampling settings")
        if o and (
            (o.row_limit_per_arm is None) != (o.row_selection == "all_eligible_indexed")
            or i.formal_bound.enabled
            or self.sensitivity.enabled
            or i.nuisance_mode != "fixed_nuisance"
            or (o.time_start and o.time_end and o.time_start >= o.time_end)
        ):
            raise ValueError("Unsupported OBD inference or window")
        if s and (
            s.n_before < m.n_splits
            or len(s.q_base) != 2
            or any(
                len(row) != 2 or any(not 0 < q * s.reward_scale < 1 for q in row)
                for row in s.q_base
            )
        ):
            raise ValueError("Check sample size and scaled 2x2 reward table")
        grid = self.sensitivity.lambda_grid
        if (
            not grid
            or grid[0] != 1
            or grid != sorted(set(grid))
            or "dr" not in self.estimation.methods
        ):
            raise ValueError("Require DR and increasing Lambda grid starting at 1")
        for items in [self.estimation.methods] + (
            [b.seeds, b.scenario_files] if b else [o.directions]
        ):
            if not items or len(items) != len(set(items)):
                raise ValueError("Empty or repeated entries")
        return self


def load(path: str | Path) -> Config:
    if Path(path).suffix == ".json":
        return Config.model_validate_json((ROOT / path).read_bytes())
    return Config.model_validate(yaml.safe_load((ROOT / path).read_text()))
