# Build-kit validation

Prepared on 12 December 2026. These checks validate the **instruction pack, scaffold, and analytical fixtures**, not an implemented CounterCheck application.

## Checks actually performed

| Check | Result and scope |
| --- | --- |
| Source reading | Both supplied PDFs were extracted and read; their problem/approach and architecture pages were visually inspected. Technical requirements were mapped to the supplied pages. |
| Source integrity | The two copied PDFs match the SHA-256 hashes and byte sizes in `sources/manifest.json`. Original source bytes were not modified. |
| Method and data review | OPE formulas, binary sensitivity scope, OBD positions and policy reconstruction, and Codex guidance were checked against primary references listed in `docs/10_SOURCES_AND_VERIFICATION.md`. |
| Cross-file review | Independent reviews checked requirements, statistical methods, OBD handling, commands, references, missing-data states, and completion claims. Corrections were integrated. |
| File structure | The final release contains 72 files, including twelve numbered technical documents, twelve stage/recovery prompts, ten complete YAML configurations, two JSON Schemas, and three mathematical fixtures. |
| Final workflow | The root instructions and nine stages require local Git checkpoints or exact blockers, append-only implementation/experiment journals, bounded novelty work, and evidence-based offline readiness. No application commit, research success, or offline run is preclaimed. |
| Startup flow | The quick start and detailed guide use uv-managed Python consistently. The initial validation was also run with third-party site packages disabled; optional YAML/schema checks skipped as documented while source, structure, syntax, and mathematical checks passed. |
| Markdown | Local links resolve and fenced code blocks are balanced. Math/code text is excluded from link matching. |
| Python scaffold | Delivered helper scripts and the minimal package scaffold parse successfully. This is syntax checking, not testing application modules that do not yet exist. |
| Instruction size | Bundled root plus each nested AGENTS file stays below 32 KiB. The user's own global instructions are outside this check. |
| Configuration | TOML and YAML parse; referenced scenario files exist; DR is primary; reward probabilities and Lambda grids pass the kit's basic checks. Full typed application validation remains a build task. |
| JSON contracts | JSON parses without non-finite constants; both schemas pass Draft 2020-12 meta-validation. |
| Missing-data schema cases | In-memory contract checks confirmed that a blocked run can retain an unknown action universe, while a completed run cannot. No artificial completed result was saved. |
| OPE fixture | Exact-fraction arithmetic verifies DM, IPW, SNIPW, DR, Switch-DR, fixed-policy paired effects, observed-logger effects, and diagnostics. |
| Simpson fixture | Independent finite-population integration verifies 0.0336, 0.0264, and 0.0696 policy values; -0.0072 policy effect; +0.0360 naive gap; +0.0432 composition term. |
| Sensitivity fixture | Exhaustive tiny box-corner calculations verify extrema, Lambda=1 normalization, tipping behavior, and latent-state calibration. |
| Setup inspector | `scripts/doctor.py` ran successfully in the authoring environment. It inspected metadata only and did not install software or authenticate. |
| Archive | The final ZIP is checked for CRC integrity and compared byte-for-byte with its source files. `MANIFEST.json` supports verification of an unchanged extracted release. |

## Commands run successfully

```bash
python3 scripts/validate_kit.py --strict
python3 -S scripts/validate_kit.py
python3 scripts/verify_fixture_math.py
python3 scripts/doctor.py
```

The final release check adds `--verify-release` after the manifest is generated. The scripts report their own scope and do not claim to validate the unbuilt application.

## What remains for local Codex

- Resolve and verify the Python 3.12 application dependencies and produce a real lock.
- Implement the CLI, scientific modules, adapters, reports, and dashboard.
- Run application unit/integration tests and actual bootstrap/coverage experiments.
- Acquire the licensed real data explicitly, verify optional legacy OBP compatibility, export and audit BTS probabilities, and run the two real-data directions.
- Generate actual experiment artifacts and a final report, then rehearse the working demo.
- Record verified local Git milestones or blockers and maintain both detailed journals during implementation.
- Investigate bounded novelty candidates and report actual findings, including negative or inconclusive results.
- Prepare local dependencies/assets/data and record actual offline rehearsal outcomes before claiming offline readiness.

No OBD rows or experimental benchmark results are bundled. No application installation, statistical coverage claim, or full-abstract reproduction is claimed by this kit. Analytical fixtures are labeled as such. `PROJECT_STATUS.md` starts at implementation not started.
