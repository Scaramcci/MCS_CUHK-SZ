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

All four independent tests passed (Python unittest exit status 0); output is in `results/verification/pretrain/check.log`. Tests isolate the production pure-Python functions through AST extraction because the local default interpreter has no PyTorch. The small fabricated dataset is explicitly a temporary testing fixture and is not experimental evidence.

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

Executed `python .../results/verification/pretrain/check_revision.py`: four tests passed, exit 0, saved in `revision.log`. Re-ran `check_pretrain.py` against the revised source: four tests passed, exit 0, saved separately in `check-revised.log`.

- **F1 resolved:** the actual AST-isolated CLI rejects adapted evaluation without a checkpoint, baseline evaluation with a checkpoint, nonexistent checkpoint directories, baseline training and checkpoint-based smoke before calling `run`. A valid checkpoint-bearing evaluation reaches the stubbed `run`.
- **F2 resolved:** static AST inspection confirms the selected `args.config` is passed to provenance and its path is the digest argument.
- **Real frozen data verified:** 5,000 train / 1,000 dev / 872 final-test examples; saved file hash matches the manifest; all split IDs and class counts match; train/dev are 2,500+2,500 and 500+500; no normalized exact intersections across the three splits, and no within-train/dev duplicates. Phrase-family independence remains unestablished.
- **Queue verified without launching experiments:** executed the actual queue with a stubbed subprocess in an isolated temporary folder. It launches all 12 unique method/seed training pairs before any evaluation, supplies checkpoints to all 12 adapted evaluations, and then runs two checkpoint-free baselines. A simulated first-process exit code 7 stops the queue after one launch. This validates orchestration logic, not GPU execution. Queue source also refuses an existing queue folder, and the production experiment refuses an existing run output.

The two previously reported required fixes are closed for these hashes. No further pretraining blocker was found in the checked CPU logic. The remaining gate is successful GPU smoke evidence and actual model budget checks; final-result verification remains outstanding.

## Returned GPU smoke evidence — five LoRA/QLoRA conditions

Independently checked `results/smoke-v1-{L-U,L-A,L-M,L-L,Q-U}/` and corresponding raw dev predictions using `results/verification/pretrain/check_smokes.py`; exit 0, output `smokes-five.log`. These GPU jobs were executed by the Implementer; this check independently recomputes their returned evidence and does not claim an independent GPU rerun.

All five records match the revised reviewed source hashes, config and frozen data. Each completed two optimizer updates / 32 examples / 950 input-plus-response tokens / 64 response tokens with finite logged losses. Each reports exactly 9,232,384 trainable parameters, the independently recomputed rank scheme, and all 196 expected target projections. Recorded peak allocated memory is 4.858 GiB for LoRA and 4.009 GiB for QLoRA, below reserved memory and device capacity.

All 16 saved development prediction records are exactly identical before and after checkpoint reload. IDs and gold labels match the frozen development slice; independently parsed outputs reproduce every saved prediction, correct count, invalid count and accuracy; prediction file hashes match. No final-test prediction file is present in these smoke outputs. This establishes returned smoke evidence consistency for these five conditions, not formal task accuracy or full-training convergence. Physical checkpoint files have not been independently hashed locally in this check.

The A-B smoke evidence remains pending. No issue blocking the five checked configurations was found.

## Returned A-B smoke evidence

Executed `check_smokes.py A-B`, exit 0; output `smoke-adapter.log`. A-B metadata, source/config/data hashes, 2 updates / 32 examples / 950 input-plus-response tokens / 64 response tokens, finite losses, prediction hashes and independently recomputed dev metrics all pass the same checks. The actual count is 9,249,716 trainable parameters, approximately 0.188% above the 9,232,384 LoRA budget. All 16 dev prediction records match after reload.

The Implementer reported runtime warnings that adapters were available but none activated. Returned metrics do not include active adapter state or gradient values. Different losses on different batches cannot establish parameter updates. Before formal A-B training, obtain runtime evidence of the active `b9` adapter, finite nonzero adapter gradients and at least one changed adapter weight after an optimizer step; record activation after loading too. This activation check is pending; the smoke evidence consistency checks above do not resolve the warning by themselves.

## A-B activation gate closed

Reviewed `tests/check_adapter_active.py` and returned `results/adapter-active-check-v2.txt`. The diagnostic uses the production `build_model`, `encode_rows` and tokenizer, verifies `b9` is active, performs a real forward/backward pass on two frozen training examples, asserts all present trainable gradients are finite, asserts at least one is nonzero, then verifies a trainable parameter changes after AdamW. It separately loads `checkpoints/smoke-v1-A-B` and verifies activation again.

Returned evidence records `ACTIVE Stack[b9]`, 112 nonzero gradient tensors (the listed first names are `b9` adapter parameters), maximum checked weight change `0.00010009109973907471`, and `RELOADED_ACTIVE Stack[b9]`. Production `build_model` already restricts trainable A-B names to adapter parameters. These combined checks directly establish adapter participation and updates on the diagnostic path, and activation of the reloaded smoke checkpoint. The availability warning occurs during model construction before each recorded active state; it does not indicate an inactive adapter in the demonstrated training or reloaded state.

All identified pretraining gates are now closed for the reviewed production hashes and six returned smoke conditions. The authorized 12-run queue may proceed on that version. This conclusion covers protocol checks and reviewed GPU evidence; the Verifier did not independently launch GPU execution. Formal-run completeness, seed statistics, final-test checkpoint evaluation, artifact transfer and final deliverables remain to be verified after their production.
