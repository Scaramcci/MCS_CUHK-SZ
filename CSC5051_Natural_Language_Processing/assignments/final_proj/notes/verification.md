# Independent verification — B9 pretraining protocol

Verifier: `/root/b9_verifier`, an independent child agent that did not implement the reviewed code. Date: 2026-11-29. Scope: pretraining static inspection and isolated CPU tests; no formal training, GPU execution, final-result verification or submission-package review was performed.

Teacher sources: `requirement/NLP-Final-Project-Guide-2026.pdf`, pp. 4–6 (deliverables, matched tokens, held-out evaluation, at least two seeds and retained negative results) and p. 22 (B9 fixed LoRA budget, allocation variants, LoRA/QLoRA/adapters, accuracy/memory/time/variance). Text extraction was readable. The original folder is singular `requirement/`; `requirements/` is absent. The operational rules are root `AGENTS.md` and `agents/verifier.md`; no course-level `AGENTS.md` was found by the scoped search. The default anti-defensive-writing skill was applied subject to the repository's evidence and completeness requirements.

Reviewed versions (SHA-256):

- `src/run_experiment.py`: `4d2260ca333fc0937180460f9f638dc9914f7fdf3f77eeb04697aabbc869f882`
- `src/protocol.py`: `f5f69568180d111753b84e586205592e32925f2a4aaace9af201b068308aa01f`
- `configs/experiment.json`: `97a68c21ec46859f11f7a5d1ddda9250daf96017daf4e2bd4c6eeeed61905188`

## Passed checks

Actual command, from repository root:

```bash
python CSC5051_Natural_Language_Processing/assignments/final_proj/results/verification/pretrain/check_pretrain.py
```

All four independent tests passed (Python unittest exit status 0); output is in `results/verification/pretrain/check.txt`. Tests isolate the production pure-Python functions through AST extraction because the local default interpreter has no PyTorch. The small fabricated dataset is explicitly a temporary testing fixture and is not experimental evidence.

1. **Masks and prompts:** a deliberately unequal-length fake label tokenizer confirms gold-independent prompt truncation, retained sentiment suffix, masked prompt/padding, supervised answer and EOS, and correct shifted target counts. This exercises the actual `encode_rows` function with a long input.
2. **Frozen split:** the actual `prepare` function removes normalized duplicates within training and against the final test, produces balanced train/dev samples, gives byte-identical output on a repeated seed, verifies the saved hash, and refuses overwriting an existing frozen split.
3. **Accumulation arithmetic:** response-token-weighted microbatch means equal the combined response-token mean, including unequal response lengths and an incomplete microbatch. The frozen 5,000 × 2 configuration gives 10,000 example exposures, 626 optimizer updates, and an eight-example tail batch per epoch.
4. **Budget:** all five LoRA/QLoRA schemes have exactly 9,232,384 requested parameters under Qwen's 28-layer projection dimensions. The adapter width formula gives 107 and a parameter count within the declared 1% tolerance. Runtime code additionally asserts injected ranks, trainable counts and frozen non-adapter parameters.

Static inspection also found that training never uses held-out labels in its forward pass, generation receives prompt-only tensors with left-padding masks, invalid generated labels count as errors, development evaluation does not select checkpoints, and final testing is an explicit command. All conditions use the same frozen examples and epochs. Loss scaling is correct for the standard causal-LM mean cross-entropy over non-ignored shifted targets; actual library behavior remains a GPU smoke-check item.

## Failed checks

**F1 — missing evaluation checkpoint guard.** `run` calls `build_model` before checking command-specific arguments. `evaluate --method L-U` (and other adaptation methods) without `--checkpoint` follows the fresh-adapter construction path and can write a complete test metric. Expected: reject an omitted checkpoint before model load or test access. Also reject a supplied checkpoint for BASE/BASE-Q, which otherwise ignores it. This is an evaluation-integrity issue; it does not change training gradients.

**F2 — configuration provenance under an alternate config.** `provenance` always hashes `configs/experiment.json` although the CLI accepts `--config`. An alternate configuration produces a recorded config object from one file and a file hash from another. Expected: hash the exact selected config path (and record that path), or remove alternate-config support. The current default configuration is unaffected.

These findings were sent to the Implementer before this report; the Verifier made no production edits.

## Warnings and checks still required

- Local PyTorch/Transformers execution was unavailable. Actual PEFT rank injection, adapter trainable count, gradients, BF16/NF4 numerical behavior, memory statistics, and save/reload equality have not been independently executed. The implemented two-step smoke command compares all 16 dev predictions before and after reloading; obtain successful smoke evidence for LoRA, QLoRA and adapter, and inspect actual budgets for every allocation before launching the full queue.
- Exact train/dev/test disjointness was tested on a fixture, not the final SST-2 snapshot. Inspect its actual manifest/hash and independently recompute normalized intersections after preparation. SST-2 phrase-family overlap remains possible and is already disclosed by code; exact deduplication does not establish family-level independence.
- Adapter comparison is approximately budget matched; the four allocation schemes and QLoRA are exactly matched. Preserve the actual adapter count and percentage difference in the table, rather than calling every method exactly equal.
- Two seeds satisfy the teacher minimum. Final statistics should include both seed values and mean ± **sample** standard deviation (ddof=1), with seed-matched differences if discussed. Two runs do not support strong significance or broad robustness claims. No aggregation implementation/results existed in this reviewed scope.
- Timing measures synchronized optimizer work and excludes load, dev generation and checkpoint save; report this scope and separately retain total runtime. Shared GPU interference affects time comparisons; process allocated/reserved memory is not total GPU memory usage.
- Save/reload comparison checks 16 dev outputs; identical outputs alone do not establish all weight values are identical. Check checkpoint hashes and independent final-checkpoint evaluation later.
- `notes/plan.md` and `notes/server-probe.md` retain earlier-stage status text. Update status when the actual training protocol and queue are finalized, without rewriting historical probe evidence.

## Required fixes and next gate

Implementer: fix F1 before final evaluation (preferably before launching the queue) and F2 before using alternate configs. Re-run affected argument/provenance tests and provide the revised source hash for verification. No blocking mathematical error was found in the reviewed training loop or parameter allocation, but this report is **not GPU runtime approval**. After successful smoke evidence and actual frozen-data checks, formal runs can proceed under the approved protocol. Final metrics, statistics, artifacts and actual submission files still require their own independent checks.

## Revision recheck — entry guards, provenance, queue and real frozen data

Same independent Verifier, 2026-11-29. Revised `run_experiment.py` SHA-256: `0a5d238ee6afed84fba4fa45cc5cb001c67b4a5fcdddff3203b4ead09524497e`. New `run_queue.py`: `634d42827f6ab86a5decc395ddedbf0b0a1c79a6b67049dcb5aa4c6a8422d2db`. Frozen data: `c612201c5573fef5f178696c2780d8ae423c1cbebddc00c7eb26903840dee962`.

Executed `python .../results/verification/pretrain/check_revision.py`: four tests passed, exit 0, saved in `revision.txt`. Re-ran `check_pretrain.py` against the revised source: four tests passed, exit 0, saved separately in `check-revised.txt`.

- **F1 resolved:** the actual AST-isolated CLI rejects adapted evaluation without a checkpoint, baseline evaluation with a checkpoint, nonexistent checkpoint directories, baseline training and checkpoint-based smoke before calling `run`. A valid checkpoint-bearing evaluation reaches the stubbed `run`.
- **F2 resolved:** static AST inspection confirms the selected `args.config` is passed to provenance and its path is the digest argument.
- **Real frozen data verified:** 5,000 train / 1,000 dev / 872 final-test examples; saved file hash matches the manifest; all split IDs and class counts match; train/dev are 2,500+2,500 and 500+500; no normalized exact intersections across the three splits, and no within-train/dev duplicates. Phrase-family independence remains unestablished.
- **Queue verified without launching experiments:** executed the actual queue with a stubbed subprocess in an isolated temporary folder. It launches all 12 unique method/seed training pairs before any evaluation, supplies checkpoints to all 12 adapted evaluations, and then runs two checkpoint-free baselines. A simulated first-process exit code 7 stops the queue after one launch. This validates orchestration logic, not GPU execution. Queue source also refuses an existing queue folder, and the production experiment refuses an existing run output.

The two previously reported required fixes are closed for these hashes. No further pretraining blocker was found in the checked CPU logic. The remaining gate is successful GPU smoke evidence and actual model budget checks; final-result verification remains outstanding.

## Returned GPU smoke evidence — five LoRA/QLoRA conditions

Independently checked `results/smoke-v1-{L-U,L-A,L-M,L-L,Q-U}/` and corresponding raw dev predictions using `results/verification/pretrain/check_smokes.py`; exit 0, output `smokes-five.txt`. These GPU jobs were executed by the Implementer; this check independently recomputes their returned evidence and does not claim an independent GPU rerun.

All five records match the revised reviewed source hashes, config and frozen data. Each completed two optimizer updates / 32 examples / 950 input-plus-response tokens / 64 response tokens with finite logged losses. Each reports exactly 9,232,384 trainable parameters, the independently recomputed rank scheme, and all 196 expected target projections. Recorded peak allocated memory is 4.858 GiB for LoRA and 4.009 GiB for QLoRA, below reserved memory and device capacity.

All 16 saved development prediction records are exactly identical before and after checkpoint reload. IDs and gold labels match the frozen development slice; independently parsed outputs reproduce every saved prediction, correct count, invalid count and accuracy; prediction file hashes match. No final-test prediction file is present in these smoke outputs. This establishes returned smoke evidence consistency for these five conditions, not formal task accuracy or full-training convergence. Physical checkpoint files have not been independently hashed locally in this check.

The A-B smoke evidence remains pending. No issue blocking the five checked configurations was found.

## Returned A-B smoke evidence

Executed `check_smokes.py A-B`, exit 0; output `smoke-adapter.txt`. A-B metadata, source/config/data hashes, 2 updates / 32 examples / 950 input-plus-response tokens / 64 response tokens, finite losses, prediction hashes and independently recomputed dev metrics all pass the same checks. The actual count is 9,249,716 trainable parameters, approximately 0.188% above the 9,232,384 LoRA budget. All 16 dev prediction records match after reload.

The Implementer reported runtime warnings that adapters were available but none activated. Returned metrics do not include active adapter state or gradient values. Different losses on different batches cannot establish parameter updates. Before formal A-B training, obtain runtime evidence of the active `b9` adapter, finite nonzero adapter gradients and at least one changed adapter weight after an optimizer step; record activation after loading too. This activation check is pending; the smoke evidence consistency checks above do not resolve the warning by themselves.

## A-B activation gate closed

Reviewed `tests/check_adapter_active.py` and returned `results/adapter-active-check-v2.txt`. The diagnostic uses the production `build_model`, `encode_rows` and tokenizer, verifies `b9` is active, performs a real forward/backward pass on two frozen training examples, asserts all present trainable gradients are finite, asserts at least one is nonzero, then verifies a trainable parameter changes after AdamW. It separately loads `checkpoints/smoke-v1-A-B` and verifies activation again.

Returned evidence records `ACTIVE Stack[b9]`, 112 nonzero gradient tensors (the listed first names are `b9` adapter parameters), maximum checked weight change `0.00010009109973907471`, and `RELOADED_ACTIVE Stack[b9]`. Production `build_model` already restricts trainable A-B names to adapter parameters. These combined checks directly establish adapter participation and updates on the diagnostic path, and activation of the reloaded smoke checkpoint. The availability warning occurs during model construction before each recorded active state; it does not indicate an inactive adapter in the demonstrated training or reloaded state.

All identified pretraining gates are now closed for the reviewed production hashes and six returned smoke conditions. The authorized 12-run queue may proceed on that version. This conclusion covers protocol checks and reviewed GPU evidence; the Verifier did not independently launch GPU execution. Formal-run completeness, seed statistics, final-test checkpoint evaluation, artifact transfer and final deliverables remain to be verified after their production.

## Aggregation and allocation-plot preflight (formal queue running)

Reviewed `src/summarize.py` SHA-256 `fca3d8e2c75570d28b254ede9e858e542f70060e4a1c68da388572c7b42664dc` and `src/plot_allocation.py` SHA-256 `4a016c4ca01d06546f13df5b0ef618c5b169243198cbbebe0cd7bf97fda9b48a`. Initial static review identified missing metadata/baseline completeness checks; the Implementer fixed them before this verified version. No production source was edited by the Verifier.

Executed `results/verification/pretrain/check_summary_contract.py` (exit 0; `summary-contract.txt`). The test AST-isolates the actual aggregation stage before file output and feeds explicitly synthetic in-memory predictions. It verifies the independent known answer: accuracies 100% and 50% produce mean 75% and sample SD 35.3553390593 percentage points. It separately corrupts update count, data hash, baseline completion status, method identity and baseline prediction hash: every corruption is rejected by the revised implementation. Synthetic fixture values were never written as experiment results.

Static checks confirm matching config objects/hashes, data hashes, method/seed/mode/completion, expected optimizer updates and example exposures, checkpoint linkage, exact test IDs/gold labels, parsed outputs, correct/invalid/n/accuracy and prediction hashes for adapted and baseline evaluations. Baseline metrics now enter the input hash manifest. All-method token equality is asserted; final raw data must still establish the actual values. Learning curves use 25-update windows of logged mean response loss; the cost chart uses sample SD on the accuracy axis and means on memory/time axes. The table is intentionally specific to the frozen seed order [42, 2026].

The allocation plot recomputes ranks from `protocol.allocation` with constants matching the frozen Qwen2.5-1.5B configuration (28 layers, rank 8, attention cost 9,728 and MLP cost 31,488). It consumes no test metrics. Neither plot rendering nor final real-result aggregation was executed by this check. The formal queue was still running; no conclusion about complete formal results is made here.


## Trackable verification evidence

All six verification `.log` files have byte-identical `.txt` copies in `results/verification/pretrain/`; the original logs remain untouched. References above now point to the text copies. `log-copies.json` records each source/copy pair and SHA-256. This accommodates the repository-wide `*.log` ignore rule without deleting execution records.

## Descriptive case-analysis static review

Reviewed `src/analyze_cases.py`, SHA-256 `ba9118d2690aef40f4eebd0255e4d96d7019e5da1d968465a652f063322103a9`. Static arithmetic for paired gained/lost counts and net percentage-point differences is correct. Cases choose the minimum ID within prespecified common-error / attention-gain / attention-loss predicates and show both disagreement directions. Seed 42 and named methods are consistent with the frozen configuration. Dataset text is written to ignored local artifacts.

Required before final use: bind the analysis to the validated summary input hashes, or repeat identity/gold/parsing/hash/config checks. This reviewed version checks only completion status and raw length; converting raw rows into an ID dictionary can silently overwrite duplicates. The finding was returned to the Implementer. Negation and contrast are whitespace-token keyword slices; describe them as such, since punctuation, contractions or other wording can fall outside these heuristics. This stage did not run on final predictions and makes no formal-result claim.

### Case-analysis evidence binding recheck

Static recheck of revised `src/analyze_cases.py`, SHA-256 `49f3628c66f6fd3feb7833f61a45b59f1c53866d6549d7c1a898053eef74b49c`: the script now requires the matching summary prefix and verifies current metrics/prediction bytes against the validated summary's input hashes, verifies config equality and the actual data hash, and rejects duplicate prediction IDs. Thus the previously missing validation is supplied through the validated aggregation artifact plus direct checks; the issue is closed for this version. Actual final-case output remains unexecuted and will be checked after complete result transfer.

## First six completed formal training records

Executed `results/verification/pretrain/check_formal_training.py`, exit 0, output `formal-six.txt`, against A-B seed 42; L-L seeds 42/2026; L-U seed 2026; Q-U seed 42; and L-A seed 2026. All six completed training records match their method/seed identities and the reviewed source/config/data hashes. Each has exactly 626 sequential optimizer log records, 10,000 example exposures, 303,166 non-padding input-plus-response tokens and 20,000 response tokens. Logged losses, learning rates and elapsed times are finite; logged time sums equal recorded training time. Epoch assignments and independently reconstructed shuffle-order hashes match.

LoRA/QLoRA parameter counts and rank allocations match the exact 9,232,384 budget. A-B has the documented 9,249,716 count. All recorded checkpoint files are present locally and their actual bytes match the stored SHA-256 manifest: 12 A-B files and 10 files for each of the five other runs (62 files total). This verifies local transfer integrity for these checkpoints.

These are six training completions out of the planned twelve, with no final-test result examined. The project is not yet verified complete. The new `common_success_seed42` case predicate selects examples correct under all six methods, retaining minimum-ID selection and the corresponding failure category. Static logic is consistent with the planned success/failure examples; actual cases await final predictions.

## All twelve formal training records verified

Executed `check_formal_training.py` with all six methods and both seeds; exit 0, output `results/verification/pretrain/formal-twelve.txt`. All twelve pass the same source/config/data identity, actual budgets/ranks, 626-step / 10,000-example / 303,166-nonpadding-token / 20,000-response-token, finite-log, epoch-order and time-sum checks. Independently recomputed SHA-256 over all 124 locally transferred checkpoint files; every file matches its training manifest. This supersedes the six-run coverage statement, but does not claim final-test completion.

Prepared the authorized remote isolated directory `/226040255/nlp_b9_probe/project/results/verification/clean-eval-v1` using SSH with the existing control socket and no credentials written. Its `src`, `configs`, `data`, `checkpoints` and `results/data-manifest.json` symlinks reference production inputs; all new outputs will remain under the isolated directory. A preparation record was written there. No GPU verification evaluation was launched at this stage; it will wait for the formal evaluation queue to finish. The planned independent replay covers seed-42 L-U, Q-U and A-B using `/226040255/nlp_b9_probe/.venv-repro/bin/python` and reuses checkpoints without retraining.

## Complete formal prediction/statistics verification

Executed independent `check_final_results.py` on all 14 formal test outputs (12,208 prediction rows), exit 0, evidence `final-results.txt`. The checker uses its own label regex and arithmetic rather than importing the production scorer. All 872 IDs/gold labels per run, parsed predictions, correct/invalid counts, accuracy, metadata and prediction hashes match. All summary per-seed metrics, mean accuracy and sample SD match independent calculations. The 26 queue events all have exit code 0, and the latest training finish precedes the earliest test-evaluation start. Paired gained/lost counts and keyword slice counts were independently recomputed and match. Recorded-prediction replay completed with exit 0 and correctly labels itself as recorded, not live inference; its output hash is retained without duplicating dataset text in the verification report.

The first checker attempt used exact equality on percentage floats calculated with a different multiplication/division order and failed on roundoff; its output remains in `final-results-first-attempt.txt`. Only percentage comparison was changed to a 1e-12 tolerance; integer counts and IDs still require exact equality. No production result was changed.

Independently recomputed `format-diagnostic.json` via `check_format.py` (exit 0, `format-check.txt`). The post-hoc leading-label diagnostic yields BASE 812/872 (93.1193%) and BASE-Q 772/872 (88.5321%), both with zero unrecognized first labels. All twelve adapted runs have exactly the same parsed labels under the strict and leading-label protocols. The frozen primary scores remain unchanged: BASE 245/872 with 616 strict-format failures; BASE-Q 6/872 with 866. This supports describing the baseline gap as strongly affected by output-format compliance, rather than interpreting strict-format accuracy alone as sentiment capability. The prefix diagnostic is retrospective and must remain identified as such.

Clean-environment replay: L-U and Q-U completed successfully in the independent isolated environment. The initiating SSH session returned 143 after these jobs; inspection found both complete exit-0 events and no remaining inference process, and A-B had not been launched. A-B was then launched separately under its original unused run ID. This interruption did not trigger retraining or overwrite an output. Final clean-evaluation comparison is pending below.

## Independent clean-environment GPU evaluation reproduced

The independent Verifier actually executed seed-42 L-U, Q-U and A-B evaluation (no training) in the existing clean `.venv-repro` environment under the isolated remote directory. All three subprocesses exited 0. Environment, exact commands, UTC start/finish times, stdout, prediction records and metrics were returned to `results/verification/clean-eval-v1/`; `environment.json`, `events.jsonl`, `files-sha256.json` and `comparison.txt` provide trackable provenance. The environment uses Python 3.11.18, PyTorch 2.7.1, Transformers 4.57.6, PEFT 0.18.0, Adapters 1.3.0, bitsandbytes 0.50.2, datasets 3.5.0 and accelerate 1.16.0.

Executed local `check_clean_eval.py`, exit 0. Every field of all 872 raw prediction records per method is identical to its original formal evaluation, and each entire prediction file has the identical SHA-256. Correct counts reproduce exactly: L-U 833/872, Q-U 827/872, A-B 830/872. Metrics, package versions, frozen config and data identity match. This independently verifies checkpoint evaluation reproducibility for three representative families; it is not an independent full retraining or a replay of all twelve checkpoints.

Technical verification now covers all twelve completed training records, all 124 local checkpoint files, all fourteen original test evaluations, aggregate statistics/error slices, post-hoc format diagnosis, and three independently executed clean-environment GPU evaluations. No unresolved technical finding remains in these checked scopes. Final report claims/layout and the exact submission candidate require the separate independent Reviewer; they are not certified by this technical report.
