# B9 execution record

Executor: root / Implementer. Date: 2026-11-29.

The user authorized execution on the supplied single RTX A6000 48 GB server, accepting shared GPU timing estimates. The formal scope remains six methods × seeds 42 and 2026 = 12 trainings. Member names, IDs and actual contributions are left blank at the user's request. No upload, GitHub publication or course submission is authorized.

The frozen protocol is `configs/experiment.json`: Qwen2.5-1.5B, pinned revision; SST-2 pinned revision; balanced 5,000 training and 1,000 development examples; all 872 official validation examples reserved for final evaluation. Exact normalized duplicates are excluded. Two epochs, effective batch 16, microbatch 4, length 256, AdamW learning rate 1e-4, linear schedule and 6% warmup. All 12 runs use the final checkpoint. No final-test score is used to select a setting.

LoRA variants have exactly 9,232,384 trainable parameters. The sequential bottleneck adapter has width 107 and 9,249,716 parameters (+0.188%). The four allocation variants are uniform, attention-heavy, MLP-heavy and late-layer-heavy. QLoRA uses NF4 double quantization. Actual injected ranks and trainable parameter names are asserted by the training program.

`src/run_queue.py` shuffles the twelve method/seed pairs with queue seed 5051, executes one process at a time, and stops at the first failed subprocess without retry. Final evaluation follows completion of all twelve training runs. Base and quantized-base controls require evaluation only. Per-run JSON stores software versions, source/config/data hashes, hardware, timestamps and command. Raw predictions, frozen data and checkpoints remain ignored by Git.

Status at this entry: six two-step smoke tests completed; all saved/reloaded predictions on 16 development examples agree. CPU independent verification and returned GPU evidence checks are recorded by the independent verifier in `notes/verification.md`. Adapter activation warning is undergoing an extra gradient/update check. Formal training has not yet started.

The downloaded course report template is preserved as `requirement/NLP_Final_Project_Template.zip`, from https://www.overleaf.com/read/nkgjmyqghssh on 2026-11-29. It contains neurips_2024.sty, neurips_2024.tex and a sample PDF. The original sample has placeholder graphics and values; none are experimental results.

Next: finish activation check, launch queue, collect results, independently verify metrics, write the English report and poster from measured evidence, then have a separate Reviewer inspect the actual submission candidate.

## Formal launch

After independent pretraining checks closed, launched the fixed queue on the authorized machine:

```bash
nohup ../.venv/bin/python src/run_queue.py --prefix formal-v1 > results/formal-v1-queue.stdout.txt 2>&1 < /dev/null &
```

Working directory: `/226040255/nlp_b9_probe/project`. The queue's own UTC timestamps and event log are the authoritative execution record. The adapter diagnostic confirmed `Stack[b9]` before training and after loading, 112 nonzero adapter gradient tensors, finite gradients, and a positive optimizer-induced parameter change. No training source/config was changed after pretraining verification.

The first formal training (A-B, seed 42) completed with 626 updates, 10,000 presented examples, 303,166 nonpadding training tokens and 20,000 response tokens. These are training/development evidence, not final-test results. Final-test evaluation remains deferred until the entire queue finishes.

## Analysis rules fixed before final evaluation

`src/analyze_cases.py` uses descriptive keyword slices (negation/contrast) and paired gain/loss counts relative to uniform LoRA. Examples are selected by minimum held-out ID within four categories at seed 42: common success, common error, attention-allocation gain, and attention-allocation loss. Both directions are retained. These rules are fixed while formal training is still underway and before any final-test prediction is produced. If a category is empty, the script reports no example for it. It does not choose the best method from the test set to define categories.

## Completed formal experiment

All 12 training commands and 14 final evaluation commands exited 0. Queue UTC range: first training 2026-11-29T11:07:57.537358+00:00; final training finished 14:00:07.611960+00:00 (first evaluation start); last base evaluation finished 14:06:48.583848+00:00. Synchronized training updates sum to 2.7141 hours; training wall time is about 2h52m, complete formal train/evaluate queue about 2h59m. Monitoring reconnected once without restarting jobs. No formal training retry occurred. Mid-run optimizer-state resume is not implemented; the fail-fast queue did not need it in this run.

All frozen inputs, raw predictions, run evidence and 124 checkpoint files were copied to the local project. Independent validation checked all hashes, all 14 evaluations, all statistics, and three clean-environment representative checkpoint re-evaluations. See the verifier's own report for scope and preserved failed diagnostic attempts. This does not assert independent full retraining.

The raw base outputs revealed extensive continuation after the first label. A separately labelled post-hoc format diagnostic was implemented after the formal results; no training setting, primary parsing rule, or reported primary score was changed. Final report, poster and talk script are based on these real outputs and await final package review.

## Final local delivery

The independent Reviewer passed the actual `submission/b9-v3/` tree and `submission/b9-v3.zip`: 144 manifest-listed files plus the manifest, archive SHA256 `d379cc29a0442163084cabedffa138534bc49b115adf1038ed4268e9694e1f16`. Earlier candidates are preserved under `results/submission-history/`. Review evidence is in `results/review/final/` and the Reviewer-authored verdict in `notes/review.md`. Member identities/contributions remain blank at the user's request; public repository publication, registration confirmation and school submission remain team actions. No Git commit, push or external submission was performed.
