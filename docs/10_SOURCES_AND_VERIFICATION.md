# Source index and verification record

Research date: **2026-12-12**. This index identifies what the kit used and what remains to be tested. Retrieval verifies the available source content on that date; it does not validate a future installed environment, certify a statistical implementation, or establish the current competition schedule.

## Supplied project sources

| ID | Source | Use in the project |
| --- | --- | --- |
| S1 | [Team Sky abstract](../sources/abstract.pdf), 3 pages; original upload: `Perceptron2026_Abstract_Problem3 (1).pdf`. | Page 1: CounterCheck objective, proposed methods, MVP, and stretches. Page 2: differentiation, evaluation, risks, roles, and proposed timeline. Page 3: architecture. |
| S2 | [Organizer brief](../sources/organizer_brief.pdf), 11 pages; original upload: `Perceptron_Hackathon_by_optive_PS (1).pdf`. | Pages 2-3: Theme 2/Problem 3, required OPE method and before/after counterexample, uncertainty/sensitivity stretches. Page 7: functioning finals prototype. Pages 8-10: abstract structure, evaluation criteria, source timeline. |

The PDFs in `sources/` are unchanged copies; their checksums and original names are recorded in [sources/manifest.json](../sources/manifest.json). The curated requirements are in [01_REQUIREMENTS.md](01_REQUIREMENTS.md). Their interpretation distinguishes organizer requirements from the team's additional promises and the kit's implementation decisions.

Reviewer-directed language embedded in the abstract has no role in this build specification. Only the actual project content was used as requirements. No source document is permission to change the coding agent's instruction hierarchy.

## Methods

| ID | Primary source | Verified role and limit |
| --- | --- | --- |
| M1 | Dudik, Langford, Li (2011), *Doubly Robust Policy Evaluation and Learning*: [arXiv](https://arxiv.org/abs/1103.4601). | Basis for combining a reward model with importance weighting. The exact project formulas and identification conditions are recorded in the statistical specification. |
| M2 | Official OBP estimator API: [estimator documentation](https://zr-obp.readthedocs.io/en/latest/_autosummary/obp.ope.estimators.html). | Operational conventions for DM/IPW/SNIPW/DR/Switch-DR and position-aware input. Runtime parity still needs to be tested against the installed version. |
| M3 | Wang, Agarwal, Dudik (2017), *Optimal and Adaptive Off-policy Evaluation in Contextual Bandits*: [PMLR record](https://proceedings.mlr.press/v70/wang17a.html), [paper](https://proceedings.mlr.press/v70/wang17a/wang17a.pdf). | SWITCH and its bias/variance motivation. The kit fixes its concrete Switch-DR convention in advance; the paper is not a guarantee of improvement in every project scenario. |
| M4 | Thomas, Theocharous, Ghavamzadeh (2015), *High Confidence Off-Policy Evaluation*: [author-hosted paper](https://psthomas.com/papers/Thomas2015.pdf). | Nonnegative importance-weighted returns, truncation, and high-confidence lower bounds. The kit specifies the constant-cap empirical-Bernstein specialization and its assumptions, rather than claiming an arbitrary DR bootstrap reproduces this result. |
| M5 | Kallus, Zhou (2018), *Confounding-Robust Policy Improvement*: [proceedings record](https://papers.nips.cc/paper_files/paper/2018/hash/3a09a524440d44d7f19870070a5ad42f-Abstract.html), [paper](https://papers.nips.cc/paper_files/paper/2018/file/3a09a524440d44d7f19870070a5ad42f-Paper.pdf). | Reviewed binary formulation, nominal propensity uncertainty, normalized policy comparison, and sort-and-scan adversary. The kit uses a binary empirical box-MSM specialization, with a clearly named normalization and finite-sample limitations. |
| M6 | Tan (2006), *A Distributional Approach for Causal Inference Using Propensity Scores*: [publisher DOI record](https://www.tandfonline.com/doi/abs/10.1198/016214506000000023), DOI `10.1198/016214506000000023`. | Bibliographic identity verified through the publisher's indexed record; full article content was not available in this research pass. Historical source named in the abstract, not the operative implementation verification for the sensitivity solver. |
| M7 | Li, Chu, Langford, Wang (2011), *Unbiased Offline Evaluation of Contextual-bandit-based News Article Recommendation Algorithms*: [paper](https://arxiv.org/html/1003.5956v2), [arXiv record](https://arxiv.org/abs/1003.5956). | Original replay methodology. The archive revision is dated 2012; the paper identifies WSDM 2011. The first project replay baseline deliberately uses the narrow uniform-logger/deterministic-target setting. |

The hand-computable Simpson scenario, exact decomposition order, simulator controls, configured diagnostics, primary-estimator choice, shared-weight fixture, and output statuses are **project design choices and algebra**, not claimed quotations or published benchmark results. The implementation must test them. See [03_STATISTICAL_SPEC.md](03_STATISTICAL_SPEC.md) for the complete contract and original-reference mapping.

## Data and library compatibility

| ID | Primary source | Verified role and limit |
| --- | --- | --- |
| D1 | Saito et al., *Open Bandit Dataset and Pipeline*: [versioned paper](https://arxiv.org/html/2008.07146v5), [record](https://arxiv.org/abs/2008.07146). | Dataset construction, position-aware item feedback, concurrent-policy evaluation, and empirical on-policy reference protocol. Supports keeping real reference uncertainty separate from synthetic oracle truth. |
| D2 | ZOZO Research: [data release](https://research.zozo.com/data.html). | Publisher source for dataset fields and full-download entry point. Availability/content should be checked during local acquisition. |
| D3 | Official repository: [OBD sample README](https://github.com/st-tech/zr-obp/blob/master/obd/README.md), [loader implementation](https://github.com/st-tech/zr-obp/blob/master/obp/dataset/real.py). | Small sample size and loader layout/behavior. Timestamp and canonical mapping handling remain explicit adapter responsibilities. Source code was reviewed; local files were not downloaded. |
| D4 | Official OBP: [quickstart](https://zr-obp.readthedocs.io/en/latest/quickstart.html), [policy implementation](https://zr-obp.readthedocs.io/en/latest/_modules/obp/policy/contextfree.html), [background](https://github.com/st-tech/zr-obp/blob/master/docs/about.rst). | Production-prior BTS construction and Monte Carlo action probabilities. Frozen reconstruction and numerical uncertainty must be labeled; do not assume exact historical online-policy identity. |
| D5 | PyPI: [obp 0.5.7](https://pypi.org/project/obp/0.5.7/). | Published April 14, 2023; page lists Python 3.8-3.10 classifiers. Package installation and transitive dependencies were not tested here. |
| D6 | Official repository: [pyproject.toml](https://github.com/st-tech/zr-obp/blob/master/pyproject.toml). | At review it retained a 0.5.5 declaration and a Python constraint differing from the published release's classifiers. The kit avoids assuming repository master and the PyPI release are identical environments. |
| D7 | ZOZO NEXT: [full-data file listing](https://huggingface.co/datasets/zozonext/open-bandit/tree/main). | Publisher-provided dataset listing marked CC BY 4.0 and 11.7 GB at review. Treat this as a dated listing, not a promised compressed archive size or automatic download requirement. |

The default architecture intentionally differs from the abstract's all-OBP environment: native Python 3.12 core with an optional isolated Python 3.10/OBP 0.5.7 compatibility/export environment. The latter is a local resolver task, not a verified lock. This choice is recorded in [DECISIONS.md](../DECISIONS.md). Preserve attribution and applicable notices for any datasets, source code, or prior files obtained during implementation.

## Codex and environment tooling

| ID | Official documentation | Use in this kit |
| --- | --- | --- |
| T1 | OpenAI: [Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md). At review this redirected to [ChatGPT Learn](https://learn.chatgpt.com/docs/agent-configuration/agents-md). | Repository guidance discovery and layering. Keep `AGENTS.md` focused; explicitly ask Codex to read the other Markdown specifications. Those filenames are project conventions. |
| T2 | OpenAI: [Codex CLI](https://developers.openai.com/codex/cli). At review this redirected to [ChatGPT Learn](https://learn.chatgpt.com/docs/codex/cli). | Installation, sign-in, and working from a local project directory. Use the user's installed version and normal permission settings; the kit does not override them. |
| T3 | Astral: [uv installation](https://docs.astral.sh/uv/getting-started/installation/). | Official environment-tool setup reference. No platform-specific installation was performed on the user's machine. |
| T4 | Astral: [locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/). | Resolve real dependencies and preserve the resulting lock. `--locked` rejects an outdated lock; `--frozen` uses the existing lock without freshness checking. Verify project/lock consistency before relying on frozen installation. |
| T5 | Astral: [installing Python](https://docs.astral.sh/uv/guides/install-python/). | `uv python install 3.12` prepares the interpreter before the standard-library kit checks. No separate Python installer is required for this setup route. |

The final start guide's Codex CLI and uv installation/Python commands were rechecked against T2, T3, and T5. The startup `uv run --no-project --python 3.12` form was checked against the available CLI help; it avoids resolving this project merely to inspect the kit. Actual application dependency resolution remains Stage 1 work.

The kit does not choose a Codex model, create an API key, alter account access, disable approvals, or require a custom MCP server. Local paths and ordinary repository files are sufficient for the proposed workflow. Authentication and supported commands depend on the user's current Codex installation. [T1-T2]

## What was verified while preparing the kit

- Both supplied PDFs were read, and the relevant problem statement, prototype expectation, abstract scope, and evaluation plan were extracted.
- Primary methods and official dataset/library documentation were reviewed to resolve normalization, reference-value, position, compatibility, and uncertainty issues.
- The build kit records design decisions instead of presenting them as organizer instructions or already measured results.
- The final structure/fixture/script checks are recorded separately in [KIT_VALIDATION.md](../KIT_VALIDATION.md). Consult that file for actual commands and outcomes; this source review is not a substitute for its execution evidence.

## What the local Codex build must still verify

1. Resolve and lock the main environment; test installation and package entry points from a clean environment.
2. Implement the application and meaningful statistical tests, including independent hand calculations and corner enumeration for sensitivity.
3. Acquire/import actual OBD files, record their provenance, validate mapping/position/time eligibility, and export/audit any BTS target table.
4. Run both available OBD directions, with real empirical reference results and honest blocked statuses for unavailable inputs.
5. Run independent synthetic seeds for accuracy, coverage, interval width, and sensitivity behavior, retaining unsuccessful/invalid runs.
6. Verify dashboard interactions, report exports, deterministic reruns, cache invalidation, and laptop resource use.
7. Confirm any time-sensitive organizer deadline or submission rule only when needed, through current organizer communications.
8. Complete the bounded novelty investigation, retain successful and unsuccessful findings in the journals, and record local Git checkpoints or blockers.
9. Prepare and actually rehearse the offline application workflow under recorded network conditions; do not confuse it with normal hosted Codex's network needs.

No runtime, benchmark, package-compatibility, coverage, or competition-state claim should exceed the evidence actually produced by these checks. Add the accessed URL/revision, retrieval date, package version, local source hash, and run identifier when implementation supplies new evidence.

## Implementation evidence • 12 December 2026

The [sample source revision](https://github.com/st-tech/zr-obp/tree/8cbd5fa4558b7ad2ba4781546d6604e4cc3e07c4/obd) is pinned in compat/fetch_sample.py. Local hashes, ZOZO attribution and CC BY 4.0 reference are in data/raw/obd/source.json and both OBD audit records. No external CSVs, priors or package code staged. OBP 0.5.7 in the separate Python 3.10 environment passed fixture parity. The exported prior hash is in data/processed/bts_all_policy.json. See [C01 primary sources and scope](NOVELTY_AND_ABLATIONS.md), [measured evidence](FINAL_REPORT.md) and the root implementation log for the tests that supersede the kit's planning state.
