# Independent verification: seed-3407 extension

Date: 2026-12-05 (Asia/Shanghai). Verifier: `/root/b9_verifier`, independent of production implementation. Scope: authorized six-run extension described in `notes/next-round-plan.md`; current stage is pretraining verification. Root rules and `agents/verifier.md` were reread; prior teacher-source review remains applicable (guide pp. 4–5 and B9 p. 22). Branch is `master`; existing changes were preserved. The Verifier wrote only this note and `results/verification/seed-extension/` and launched no training.

## Passed checks

Executed from repository root:

```bash
python CSC5051_Natural_Language_Processing/assignments/final_proj/results/verification/seed-extension/check_preflight.py
```

Exit 0; evidence `results/verification/seed-extension/preflight.txt` includes the reviewed file hashes.

- Exact parsed config comparison confirms the only changed key is `seeds`: `[42, 2026]` becomes `[3407]`. All model/data revisions, method order, optimization, budgets and generation settings remain unchanged.
- Actual SHA-256 confirms `run_experiment.py` and `protocol.py` are byte-identical to the independently verified first-round versions. The frozen data hash is also unchanged.
- The queue diff adds only `--skip-base` and a condition around the two baseline evaluations. Its subprocess command construction and training/evaluation loops are unchanged.
- Executed the actual queue in an isolated temporary folder with stubbed subprocesses. With `--skip-base`, it generates six unique methods at seed 3407, followed by six checkpoint-based evaluations and no baseline runs. Without the flag it retains the two original baseline controls. Training command arguments before the run identifier are identical in both modes.
- Reusing a queue prefix is rejected before a new launch. A simulated exit code 9 stops the queue after one launch; no retry occurs.

Reviewed queue SHA-256: `46e2e24c1b6343cf9bd283ceb73491449220f2b7ec46a5b3084374ae2cfd3bb5`. Extension config SHA-256: `c4c0b34fd5d6662671b310f0b7a36cc527eb63d2fec650bcbfe0ace8a015e664`.

## Failed checks / required fixes

None in the checked preflight scope. Run the supplemental queue with the distinct extension prefix, `--config configs/seed-extension.json` and `--skip-base`, as planned.

## Warnings / remaining verification

This check does not establish the current remote environment, GPU execution or new experimental results. Before merging results, verify all six new training/evaluation records, checkpoint transfers and exact budgets/counts, then independently recompute the explicit old-plus-new 18-run mapping and three-seed sample standard deviation. Preserve original run configurations/hashes and the two-seed evidence. The third seed was chosen after viewing first-round results; report it as a stability extension, not an untouched new held-out test. Updated report and actual submission package require their separate independent review.

## Combined-manifest and plotting verification

Executed with the existing local reporting environment:

```bash
CSC5051_Natural_Language_Processing/assignments/final_proj/.venv-report/bin/python CSC5051_Natural_Language_Processing/assignments/final_proj/results/verification/seed-extension/check_combined.py
```

Exit 0; evidence `results/verification/seed-extension/combined-check.txt`. The checker builds explicitly synthetic input files in an isolated temporary directory, runs the actual aggregation and analysis scripts, and deletes the temporary fixture afterward. It never writes experimental metrics or plots to production output paths.

Initial static review found that duplicate entries in the manifest seed list could repeat a seed's statistics, and fixed chart limits could clip new observations. Both findings were returned to the Implementer and corrected before the tested version.

Passed checks:

- `combined-v2.json` maps precisely six methods × three seeds, with seeds 42/2026 pointing to original runs/config and seed 3407 pointing to extension runs/config. Original baseline controls remain mapped to `formal-v1`.
- Duplicate run mappings, missing mappings, duplicate seed-list entries and non-seed configuration drift are each rejected by the actual aggregation script.
- Synthetic per-seed scores 100%, 75%, 50% produce mean 75% and sample SD 25 percentage points for all six methods. The LaTeX table contains three seed columns and the correct column count.
- Real Matplotlib PDF/PNG generation succeeds. Inspection of actual figure objects confirms three learning curves per method; seed-accuracy axes include all synthetic scores; cost axes include synthetic 7 GiB and 25-minute points outside the earlier fixed ranges. This checks inclusion and generation, not a visual review of the eventual real-result layout.
- `analyze_cases.py` consumes all three seeds through explicit run mappings, producing fifteen paired comparisons and three counts per slice. `analyze_format.py` consumes all eighteen adapted runs plus the two original baseline controls.

Verified SHA-256:

- `src/summarize.py`: `7aa97854624bd51f077092f985959bb84f39579da7b1c5c6d255aed3ff921c66`
- `src/analyze_cases.py`: `ae97765d1ada1c676bdc382505819dd16d34c28c99defe7ede9fa62c5108171c`
- `src/analyze_format.py`: `9810131623de6b2a7a35932eddfc65123eb1d10f773ec90d5722a8ae6a21a36a`
- `configs/combined-v2.json`: `92d4afeae67a2979d3c50953f6e0305f79a2718f1276e3b559b839e1378a8c1a`

No unresolved finding remains in this checked merge/plotting scope. New training evidence and real three-seed results remain pending; synthetic test values support no experimental conclusion.

## Reproduction, recorded replay and packaging utilities

Executed `check_utilities.py` with the default local Python, exit 0; evidence `utilities-check.txt`. All input/output files were explicitly synthetic fixtures in a temporary verification directory. Training subprocesses were stubbed; no GPU task or actual candidate was produced.

- The full reproducer creates eighteen unique method/seed mappings across a fresh initial/extension prefix, calls the original queue then the extension queue with `--skip-base`, and invokes aggregation afterward. Existing manifest or queue paths are rejected without new launches. A simulated first command failure stops subsequent commands. Production per-run overwrite guards remain unchanged.
- Recorded replay resolves a synthetic seed-3407 prediction through the summary's actual nondefault run name, verifies its file/data hashes and reports the correct recorded label without inference.
- Initial static packaging review identified hardcoded original baseline names; the Implementer changed these to the summary's actual baseline run mapping. The revised packager successfully assembled a synthetic non-`formal-v1` layout containing all eighteen lightweight training records and mapped baseline records. Every copied file matched its package manifest hash; raw predictions, checkpoints and data directories were absent. A second attempt with the same candidate version was rejected, leaving the existing archive hash unchanged. Extension preflight metadata is now optional when absent, by static inspection.

Verified hashes: `reproduce_three_seeds.py` = `47ee03f6704b310fcbc47aec7c4914334f88146afc340aaec400a0816ec299a9`; `replay_prediction.py` = `83275750eed95d6ccb77f7b19129b64c9f269bd1115fe900fec9344c6fc0eefd`; `package_submission.py` = `93ef15e250ee3734aa1e3430f8531ee554df4b4050aaea437459d12d37275530`.

The reported utility issue is closed for this version. These tests verify script behavior and fixture assembly; they do not certify the real final submission, which still requires independent review of the actual candidate files.

## First extension training and environment evidence

Executed `check_training.py` (default L-L), exit 0, output `first-training.txt`. Independently parsed and normalized package names in the original 61-line requirements lock and new `requirements-metadata.txt`; all 61 package versions match exactly. The extension `requirements-frozen.txt` is empty, so it was not used as evidence; the populated metadata file supplies the verified comparison.

L-L seed 3407 completed with matching source/config/data hashes and the original exact 9,232,384 budget/ranks. All 626 step records and two epoch assignments are present; finite logged losses/rates/times, summed training duration, 10,000 examples, 303,166 non-padding tokens and 20,000 response tokens match. Both shuffle-order hashes reproduce from seed 3407. Logged optimizer work totals 14.9265 minutes; this is a recorded extension timing, not an inference about general hardware speed.

Checkpoint manifest lists ten files, but the new local checkpoint directory was not yet present at this check. Transfer integrity remains pending. No final-test output was accessed and no GPU task was started by the Verifier. The recently added batch timing and manifest/config input hashes will be included in final real-result checks; the earlier aggregation hash applies only to its tested version.

## First three transferred checkpoints and timing-summary recheck

Executed `check_training.py L-L L-M L-U`, exit 0 (`three-training.txt`). All three seed-3407 completed training records pass the same count, budget/rank, source/config/data hash, finite-log, timing-sum and shuffle checks. All thirty locally transferred checkpoint files were read and their SHA-256 values match the three checkpoint manifests. This closes the earlier pending L-L transfer check. No final-test files were read.

Re-executed the full isolated synthetic aggregation/plotting check after adding different seed-specific durations: initial durations of 10 and 20 minutes, extension duration of 45 minutes. `timing_by_batch` correctly reports initial mean 15 minutes and extension 45 minutes, while overall cost plotting uses the 25-minute three-run mean. Manifest and both original config file hashes match their actual bytes. Previously checked duplicate/missing/drift rejection, mean/sample SD, plotting coverage and analysis mapping continue to pass. Evidence: `combined-timing-check.txt`, exit 0. Verified updated `summarize.py` SHA-256: `b9b677e9f59b7ab9155526c745f467a7f5466d73c50d183340e6cf0ed5480c22`.

The batch-timing logic intentionally refers to seeds 42/2026 and 3407, matching this project's explicit extension protocol. These tests do not imply support for arbitrary other seed manifests. Remaining real extension runs and final three-seed statistics await completion.

## Complete extension and merged real-result checks

Executed `check_training.py L-U L-A L-M L-L Q-U A-B`, exit 0 (`six-training.txt`). All six new training records pass the original exact step/example/token counts, source/config/data hashes, allocation budgets, finite logs, timing sums and seeded shuffle checks. All 62 new local checkpoint files match their recorded SHA-256. Combined with the prior 124-file first-round check, local checkpoint transfer integrity is verified for eighteen runs.

Executed independent `check_final.py`, exit 0 (`final-check.txt`). It reads actual predictions and uses its own strict label parser and sample-variance arithmetic, without importing the production scorer. All eighteen adapted runs and two original controls (17,440 records) match frozen test IDs, labels, parsed outputs and recorded counts. Config comparisons retain each run's original seed-list config and exact config hash. All summary input hashes, including combined manifest and original configs, match actual bytes. The script independently verifies the three-seed mean/sample SD, initial-versus-extension timing, fifteen paired comparisons, keyword slices and all twenty post-hoc formatting diagnostics. Adapted predictions remain identical under strict and prefix parsing.

The first-round 26 events and extension 12 events all record exit 0. Within each batch all training finishes before that batch's first final evaluation. This does not imply that the extension was blind to first-round test results: it was explicitly added after reviewing them.

Verified means ± sample SD (%): L-U 95.18349 ± 0.34404; L-A 95.14526 ± 0.13242; L-M 94.99235 ± 0.13242; L-L 95.25994 ± 0.46347; Q-U 94.57187 ± 0.28860; A-B 95.18349 ± 0.34404. L-L's mean advantage over uniform LoRA is about 0.07645 percentage points, and its seed-3407 accuracy is below uniform LoRA's. These observations support a small observed average difference with seed-dependent ordering, not a significance claim.

Independent seed-3407 clean-environment evaluation was launched in the separately authorized remote `results/verification/seed-extension-clean/` directory. Inputs are symlinks to the unchanged production data/code/checkpoints; all output stays isolated. No training command was launched. Results are pending the comparison below.

## Independent seed-3407 evaluation reproduction completed

The independent Verifier actually ran L-U, Q-U and A-B seed-3407 checkpoint evaluation using the server's separate `.venv-repro` Python environment after the formal queue finished. All three evaluations exited 0; no training was performed. Exact commands, timestamps, driver, stdout, environment, metrics and raw predictions are returned under `results/verification/seed-extension/clean/`. Environment versions match the formal records. The detached driver avoided interrupting the GPU subprocesses when the SSH setup session returned.

Executed `check_clean.py`, exit 0 (`clean/comparison.txt`). Each replay reproduces every field of all 872 formal prediction records exactly, including identical entire-file SHA-256. Correct counts: L-U 830, Q-U 822, A-B 827. Config/data identities, dependency versions and score metrics match. `clean/files-sha256.json` records transferred evidence hashes. This is independent evaluation reproduction for three representative method families, not independent retraining of the six new runs.

**Technical conclusion:** all six extension training records and 62 checkpoint files, the merged eighteen-run/twenty-output statistics, input hashes, queue ordering, error/format analyses and three independent GPU evaluation replays pass the checked scope. No unresolved technical issue remains in this scope. Updated report claims, real plot legibility, member placeholders and the exact final candidate still require the separate Reviewer; this note does not mark a submission ready or submitted.

Final statistics recheck after the Implementer's annotation-position adjustment: `check_final.py` exited 0 again (`final-check-after-layout.txt`). Current `src/summarize.py` SHA-256 is `085f33bc740eb2683c26eee652478a275214125ff87fe7bf58346d7a0c42ae1f`; current `results/summary/summary.json` SHA-256 is `4fdd389c2020d1257a90b39684333ea89305bf9f22985c3721dfa1f84edbba3d`. Real-result statistics and all referenced input hashes remain verified. Annotation appearance is left to the actual-document Reviewer.
