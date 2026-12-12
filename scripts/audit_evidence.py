"""Independently check the delivered local study denominators, arithmetic and run artifacts."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from countercheck.config import ROOT, load
from countercheck.reporting import primary, validate
from countercheck.storage import read


def require(condition: bool, reason: str):
    if not condition:
        raise ValueError(reason)


def main():
    root = ROOT / "artifacts"
    files = {}

    def record(path: Path):
        files[str(path.relative_to(root))] = dict(
            bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest()
        )

    for folder in ["simpson", "obd/random_to_bts", "obd/bts_to_random"]:
        directory = root / folder
        run = read(directory / "run.json")
        validate(run)
        require(run["status"] == "completed", folder)
        record(directory / "run.json")
        for item in run["artifacts"]:
            f = directory / item["path"]
            record(f)
            require(files[str(f.relative_to(root))]["sha256"] == item["sha256"], str(f))
        scores = pd.read_parquet(directory / "scores.parquet")
        require(not set(scores) & {"true_pscore", "latent", "potential", "oracle", "u"}, folder)
        require(scores.row_id.is_unique and scores.fold_id.notna().all(), folder)
        reward = scores.reward

        def dr(side, scores=scores, reward=reward):
            return scores["q_" + side] + scores[side + "_prob_factual"] / scores.pscore * (
                reward - scores.q_factual
            )

        ref = reward if folder.startswith("obd") else dr("reference")
        np.testing.assert_allclose((dr("target") - ref).mean(), primary(run)["uplift"], atol=1e-13)
        if folder.startswith("obd"):
            obs = pd.read_parquet(directory / "observed.parquet")
            require(obs.position.eq(0).all() and obs.row_id.equals(scores.row_id), folder)
            require(
                "reference_weight" not in scores and run["verdict"]["status"] == "no_verdict",
                folder,
            )
            a = read(directory / "audit.json")
            temporal = a["temporal"]
            np.testing.assert_allclose(
                a["naive"]["gap"] - temporal["concurrent_gap"], temporal["combined_shift"]
            )
            for file in a["source_files"]:
                require(
                    hashlib.sha256(Path(file["path"]).read_bytes()).hexdigest() == file["sha256"],
                    file["path"],
                )
    study = root / "coverage"
    for directory in [study, root / "ablation/final"]:
        for f in directory.rglob("*"):
            if f.is_file():
                record(f)
    attempts = [read(f) for f in study.glob("attempts/*/*.json")]
    b = load("configs/coverage.yaml").benchmark
    expected = {(load(f).name, s) for s in b.seeds for f in b.scenario_files}
    require(
        len(attempts) == len(expected)
        and {(x["scenario"], x["seed"]) for x in attempts} == expected,
        "Study grid",
    )
    metrics = pd.read_csv(study / "metrics.csv")
    for scenario in metrics.scenario.unique():
        group = [x for x in attempts if x["scenario"] == scenario]
        require(len({x["data"] for x in group}) == 100, scenario)
        covered = []
        for item in group:
            ci = primary(dict(estimates=item["results"]))["intervals"][2]
            covered.append(ci["lower"] <= item["truth"]["uplift"] <= ci["upper"])
        row = metrics.query('scenario==@scenario and method=="dr" and quantity=="uplift"').iloc[0]
        require(sum(covered) == row.covered and row.valid_intervals == 100, scenario)
    pairs = read(root / "ablation/final/pairs.json")
    require(sorted(r["seed"] for r in pairs) == list(range(400, 500)), "Ablation grid")
    require(sum(r["base"] != r["gated"] for r in pairs) == 20, "Paired decision loss")
    (root / "evidence-manifest.json").write_text(json.dumps(files, indent=2))
    print(
        f"Checked {len(attempts)} replications, {len(pairs)} ablation pairs and three saved DR runs. Indexed {len(files)} artifacts."
    )


if __name__ == "__main__":
    main()
