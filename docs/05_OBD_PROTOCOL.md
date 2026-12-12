# Open Bandit Dataset implementation protocol

Status: build specification, verified against primary sources on 2026-12-12. The application command below is a target interface to implement, not an already working program.

```bash
countercheck obd --config configs/obd.yaml --output artifacts/obd
```

## 1. Decisions for the local build

- Keep the native CounterCheck core on Python 3.12. Put `obp==0.5.7` in a separate Python 3.10 compatibility environment for parity checks and BTS policy export. Resolve and lock that environment locally; do not install it into the core environment or claim it was tested before it is.
- Default to campaign `all`, normalized position `0`, and a maximum of 100,000 eligible rows per logging arm. Treat a smaller public sample as a smoke experiment. Report the actual number of rows and clicks.
- Load local files from `data/raw/obd`. Do not automatically download the full dataset. The synthetic demo remains usable if the real data or optional compatibility environment is unavailable.
- Evaluate a fixed policy on a specified population. The default OBD target is click probability per recommendation at one fixed position, not total clicks per three-item slate or long-run policy value.

## 2. Verified external facts and their implications

The official OBD description identifies a randomized comparison of Random and Bernoulli Thompson Sampling (BTS), three recommendation positions, timestamps, clicks, item identifiers, propensity scores, user features, and item features. Its propensity is the probability of an item at a position. Therefore select the same position in both arms and retain the logged propensity unchanged. [R1]

The official example data contain 10,000 records per campaign-policy pair. OBP's loader accepts a root directory and internally appends `<behavior_policy>/<campaign>`; it reads `<campaign>.csv` and `item_context.csv`. The loader sorts timestamps, but its returned bandit-feedback dictionary does not include them. CounterCheck must preserve timestamps and original row identities independently. [R2, R3]

The OBD paper uses the concurrent evaluation arm's observed mean as an on-policy Monte Carlo reference. Its reported propensities were computed by Monte Carlo using the collection policies' parameters. Use the UI label **observed on-policy reference**, with a sampling interval and row count; reserve **oracle truth** for simulation. The paper uses a position-local click model. [R4]

OBP publishes a BTS reconstruction using its ZOZOTOWN Beta priors. Its documentation describes a policy pretrained before collection and approximately converged. The public API computes action probabilities by Monte Carlo; this is a frozen production-prior reconstruction, with numerical and possible policy-mismatch uncertainty. It is not an exact reconstruction of every online update. [R5, R6, R7]

PyPI's 0.5.7 release was uploaded on April 14, 2023 and lists Python 3.8-3.10 classifiers. GitHub's current master `pyproject.toml` still labels itself 0.5.5 and has a different Python constraint. These disagree as sources of installation instructions. Use the specific published release in an isolated environment, inspect its resolved metadata, run import/parity tests, and record the actual package versions. Do not use GitHub master as an unexamined substitute for the published release. [R8, R9]

## 3. Local data layout and import contract

Support the canonical loader layout below. A flat export may be supported only through an explicit adapter configuration; do not silently guess which file belongs to an arm.

```text
data/raw/obd/
  random/all/all.csv
  random/all/item_context.csv
  bts/all/all.csv
  bts/all/item_context.csv
```

Importer output must conform to the central project data contract. At minimum preserve:

| Field | Requirement |
| --- | --- |
| `row_id` | Stable source-file identity plus original row number; assign before sorting/filtering. |
| `timestamp` | Original value plus a parsed, consistently documented representation. Do not invent a timezone absent from metadata. |
| `action` | Shared zero-based index derived from the campaign's canonical item universe. Keep a reversible raw-ID mapping. |
| `position` | Normalize raw positions consistently before filtering. Default mapping is raw 1/2/3 to 0/1/2 when verified in this file version. |
| `reward` | Click in `{0,1}`. |
| `pscore` | Finite logged probability in `(0,1]`; no epsilon repair. |
| `behavior_policy` | `random` or `bts` from provenance. |
| `context` | Approved pre-action user features, transformed using training folds only. |
| `action_context` | Item metadata aligned to the same canonical action map. |
| `campaign` | Exact campaign used for both arms and the policy export. |
| `source_metadata` | Source URL/revision if available, file SHA-256, sample/full designation, filters, retained/dropped counts. |

Never infer the action universe from the unique actions observed in a capped sample. Rare actions can be absent. Align the universe with the item metadata and any production-prior array; validate their correspondence. Do not hard-code 80 actions or independently fit action encoders in each arm. An unresolved mapping mismatch must fail with an actionable error.

Do not recalculate position ranks within a filtered subset: that could turn raw position 2 into index 0. Validate the global mapping first. Do not multiply the item propensity by the probability of selecting the A/B arm; the OPE analysis conditions on the chosen logging arm.

Preserve CSV index columns only as provenance when appropriate; never use an unnamed index as a model feature. Do not assume timestamps identify unique users or impressions. If a genuine impression/session ID is available, retain it and keep all of its rows in one fold/resampling unit. Otherwise record that such clustering cannot be recovered.

### Feature leakage rules

Use verified `user_feature_*` columns as the default pre-action context. Candidate action ID and item features enter the reward model as candidate-action features. Exclude click, propensity, arm label, row index, post-outcome aggregates, and outputs of evaluation from reward-model inputs. In particular, an observed-action indicator must not remain fixed while predicting rewards for other candidate actions.

The official raw data also describe user-item affinity scores. Keep them out of the default feature set until the adapter verifies their exact column schema and pre-action timing. If they form per-candidate features, index the candidate's own score; never use the logged item's affinity as though it described every action. Calendar features can be an explicitly documented extension when computed only from available timestamps.

Fit category encoders, imputers, scalers, and models on each training fold, then transform its held-out fold. Unknown categories need a defined fallback. Handle folds with one reward class using a fitted constant model rather than crashing or taking a positive-class probability from the wrong column.

## 4. Two evaluation directions

### Random logs to BTS target

1. Import eligible Random rows and the separately held-out concurrent BTS reference rows.
2. Obtain a frozen BTS probability table from the optional compatibility exporter. The official API pattern is:

   ```python
   from obp.policy import BernoulliTS

   policy = BernoulliTS(
       n_actions=k,
       len_list=3,
       is_zozotown_prior=True,
       campaign="all",
       random_state=12345,
   )
   probability_table = policy.compute_batch_action_dist(
       n_rounds=1, n_sim=100000
   )[0]  # shape: (k, 3)
   ```

3. Export numeric arrays to `data/processed/bts_all_policy.npz` and metadata to `data/processed/bts_all_policy.json`, as configured in `configs/obd.yaml`. Include campaign, canonical item order, position order, package version, prior-file hash, simulation count, RNG seed, and creation time. The core reads this portable artifact without importing OBP; load NPZ with `allow_pickle=False`. Verify array shape, finite nonnegative entries, and column sums of one.
4. Use the column for the selected position as the target policy distribution. Cache one `K x 3` table and broadcast/read in chunks. Do not materialize a full-dataset `N x K x 3` tensor.
5. Keep the policy fixed: never update its prior using the held-out BTS reference rewards. Check a second independent Monte Carlo export or a larger simulation count to assess numerical stability; this is a diagnostic, not a proof of equivalence to the logging policy.
6. Compare reconstructed probabilities with logged BTS propensities for the corresponding action-position pairs. Report discrepancy summaries and any time variation. A mismatch makes the reference only an approximate comparator for this reconstructed target; do not report an exact policy-validation result.

Monte Carlo zero counts are not proof that the true BTS probability is zero. Report them explicitly. Do not add arbitrary epsilon and call the resulting distribution the same production policy. If zero counts matter for the evaluation, increase simulation effort or label the finite simulated table as the actual target under study and qualify the on-policy comparison.

### BTS logs to Random target

Use the observed BTS propensity as the denominator and the uniform target probability `1 / K` for every action at the selected position. A uniform policy is defined over the canonical eligible universe, not only actions observed in the sample. Use the concurrent Random arm as the observed on-policy reference. Report importance-weight tails, effective sample size, the number of clicks, and any low-support diagnostics. Do not promise that this direction is always harder; measure it.

### Both directions

Define primary OBD uplift as the target OPE value minus the observed behavior-arm mean on the **same eligible source rows**, with `reference_kind="observed_logger"`. This baseline does not require reconstructing the full probability distribution of the logging policy. For DR, the per-row uplift contribution is `z_target_i - reward_i`; average it and bootstrap the source rows together. For SNIPW, recompute the target ratio and subtract the source mean within each shared resample. The behavior-arm mean used as baseline and the opposite-arm mean used to validate the target are distinct quantities and must have distinct fields and UI labels. Synthetic experiments retain their explicit fixed reference-policy distribution. Fit reward models on the behavior arm only using held-out folds. The target arm is reserved for validation; its rewards must not choose the estimator, clipping threshold, model, or hyperparameters used in the headline result. A dedicated validation split can be added, but its role must be fixed and recorded before evaluating the final reference.

Keep the target policy frozen before scoring. Report native/OBP parity on a small identical array fixture when the optional environment works. A passing parity check validates implementation agreement, not causal assumptions or coverage. In `observed_logger` mode, omit fixed-reference probability/prediction columns and set `diagnostics.reference_weights` to `null`; do not invent a full logging-policy table. Report `support_assessment` as `verified`, `partial`, `unknown`, or `violated`, with its evidence. Factual positive propensities alone cannot verify counterfactual support for every target action.

## 5. Eligibility, row caps, and time comparisons

Use the same campaign, position, valid-action rules, and common timestamp window for both arms. Write exact start/end boundaries and their inclusivity to the manifest. A reproducible row cap should sample from that window without selecting on reward; use a recorded seed and preserve time coverage. Do not compare the first 100,000 Random rows with the first 100,000 BTS rows if those caps cover different times. Report all raw, eligible, and sampled counts and missingness.

For the separate before/after demonstration, define early and late boundaries once for both arms. Let `R_early`, `R_late`, and `B_late` be observed Random-early, Random-late, and BTS-late means under declared eligibility. Then:

```text
naive_gap = B_late - R_early
late_concurrent_gap = B_late - R_late
naive_gap - late_concurrent_gap = R_late - R_early
```

This is an observable mean identity. It does not by itself isolate composition shift from changes in the reward process. Exact composition/drift decomposition belongs in the simulator, where the relevant counterfactual worlds are defined. Do not choose a favorable time split after inspecting outcomes. If the real data show little divergence, show that result and rely on the predetermined synthetic counterexample for the main causal demonstration.

That displayed orientation is the Random-to-BTS comparison. For a BTS-to-Random run, either mark this particular naive comparison unavailable or construct the explicitly reversed counterpart: `Random_late - BTS_early`, with `Random_late - BTS_late` as its concurrent gap and `BTS_late - BTS_early` as the residual. Do not place a Random-to-BTS naive change beside a BTS-to-Random OPE uplift as though their directions agree. Preserve the source populations and windows in either case.

Synthetic and real evaluation labels must remain distinct. An OPE estimate for an early context distribution is not automatically an estimate for a later context distribution. Any transport/reweighting extension must define its assumptions and implementation separately.

## 6. Uncertainty and benchmark interpretation

Follow the project's statistical specification for estimator intervals. Also quantify the on-policy reference's sampling variability. Repeated subsamples compared with one finite observed reference are **reference agreement/stability** experiments, not proof of nominal coverage of an unknown real-world true value. Primary interval-coverage claims must use independent synthetic data sets with known oracle values.

Record the resampling unit and dependence assumptions. A fixed position avoids mechanically treating all three slots from an impression as independent rows, but it does not prove that different users/times are independent. Where trustworthy cluster identifiers are absent, say so. Time-block resampling can be a documented dependence sensitivity check, not an automatic finite-sample guarantee.

Ordinary bootstrap intervals conditional on one exported BTS table do not include its reconstruction uncertainty. Label that conditioning and include a separate Monte Carlo stability check. Preserve finite out-of-range raw OPE point estimates and intervals in machine-readable outputs; any display clipping must be explicitly labeled.

## 7. Data access and graceful failure

Start with the official small sample or an explicit user-provided local extraction. The official full download is linked from the ZOZO data page. The ZOZO NEXT Hugging Face dataset is another publisher-provided source; its file listing showed 11.7 GB when checked, so do not assume the full collection is a small dependency. [R1, R2, R10]

Download/setup code must stream files, validate paths on archive extraction, record provenance and hashes, and keep data out of Git. Make downloads explicit operations. Preserve the source's attribution and license information. The publisher labels OBD CC BY 4.0; copied OBP implementation or prior files must retain their applicable notices. [R4, R7, R10]

If local data are missing, exit the OBD command clearly with the expected layout and official source links. If a BTS export is missing, mark Random-to-BTS unavailable while allowing BTS-to-Random when its local logs exist. Do not produce fake OBD numbers, silently swap in simulation, or mark the OBD milestone complete. The app should still show the working synthetic demo and an explicit real-data status.

Use detail codes such as `not_run`, `missing_data`, `missing_policy_artifact`, `invalid_data`, `policy_mismatch`, and `completed` in `dataset.source_status`, plus actionable `errors` when applicable. They are **not** replacements for the run schema's top-level `status` enum. A direction with missing required inputs is `blocked`; invalid input or failed computation is `failed`; an incomplete analysis can be `partial`. A computationally completed analysis can retain `status="completed"` while its benchmark is `approximate` and its verdict is `no_verdict`. Keep those evidence states distinct.

Each requested direction has its own record because `run-result.schema.json` defines one target and estimand per record. Write `random_to_bts/run.json` and `bts_to_random/run.json` beneath the requested output directory, and a parent `manifest.json` listing the direction, record path, and outcome. Preserve a successful direction if the other is blocked. For a blocked record, unknown action-universe/hash information stays null according to the result contract; do not create fake observed-feedback metadata or choose a made-up action count.

Keep substantive errors nonzero in the CLI; optional missing data in a whole-project demo should be visible and recorded without disabling the synthetic flow. Rendering a blocked real-data record must not import the legacy helper, attempt a download, or prevent opening the independent synthetic results.

## 8. Acceptance evidence

- Import both arms with a shared action map and correct fixed-position propensity indexing.
- Reject zero/NaN propensity, malformed policies, action-map mismatch, or incompatible time windows.
- Preserve stable row identities, timestamps, campaign, position, and source hashes after filtering.
- Reproduce uniform target probabilities analytically and BTS exports with recorded provenance.
- Run both directions when inputs exist; otherwise produce explicit unavailable statuses.
- Keep target-arm rewards out of fitted behavior-arm models and estimator selection.
- Produce estimator results, paired policy comparisons, reference estimates, diagnostics, interval assumptions, and a run manifest.
- Label sample/full data, approximate BTS correspondence, and empirical-reference limitations in the verdict card.

## Primary references

- **R1:** ZOZO Research data release: <https://research.zozo.com/data.html>
- **R2:** Official OBD sample description: <https://github.com/st-tech/zr-obp/blob/master/obd/README.md>
- **R3:** Official loader source: <https://github.com/st-tech/zr-obp/blob/master/obp/dataset/real.py>
- **R4:** Saito et al., *Open Bandit Dataset and Pipeline*, sections 3 and 5 and Appendix D: <https://arxiv.org/html/2008.07146v5>
- **R5:** Official production-policy replication guide: <https://zr-obp.readthedocs.io/en/latest/quickstart.html>
- **R6:** Official dataset/background documentation: <https://github.com/st-tech/zr-obp/blob/master/docs/about.rst>
- **R7:** Official Random/BernoulliTS implementation: <https://zr-obp.readthedocs.io/en/latest/_modules/obp/policy/contextfree.html>
- **R8:** Published OBP 0.5.7 release metadata: <https://pypi.org/project/obp/0.5.7/>
- **R9:** Repository dependency declaration, which currently differs from release metadata: <https://github.com/st-tech/zr-obp/blob/master/pyproject.toml>
- **R10:** ZOZO NEXT full-data listing: <https://huggingface.co/datasets/zozonext/open-bandit/tree/main>

External APIs and download availability may change. Verify them during the local build and record exact resolved versions; the methodological requirements above remain the acceptance contract.
