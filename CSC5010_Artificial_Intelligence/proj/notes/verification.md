# Independent technical verification

Executor: `/root/technical_verifier`, who did not implement the tested code or author reports. Date: 2026-11-29. This is a technical check, not final submission approval. Final package review belongs to `/root/requirements_reviewer`.

## Version and evidence

The first check is recorded in `results/verification/check-20261129/results.json` with SHA-256 of source files and reloaded checkpoints. Exact command (repository root):

```bash
OPENBLAS_NUM_THREADS=4 /home/scarramcci/miniconda3/envs/NLP/bin/python -u CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/verify.py > CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/stdout.txt 2>&1
```

Exit status: 0. These are independent inference/evaluation checks in the installed environment; they are not a fresh-environment reproduction of complete training.

## Passed checks

- Corrected Transformer multi-head attention matches an explicit per-example/per-head reference on a 2×7×12 tensor with 3 heads; max absolute error 1.79e-7.
- A deliberately unbalanced 129-record fixture exercises a 128+1 final batch. All records contribute and cross-entropy is sample weighted (loss difference from a single full batch below 1e-8).
- Encoding independently checked for unknown characters, punctuation removal, empty cleaned text, right padding and truncation to 32 characters.
- The retained common A/B split contains train=44,873, dev=2,499, test=2,500. Exact and punctuation-cleaned cross-split intersections are empty. Original test text/order is retained.
- Both Transformer final checkpoints reload on CPU. Inference with batch size 91 produces all 2,500 predictions identical to original GPU output. A accuracy=0.9048, independently recomputed loss=0.3371460907; B accuracy=0.8804, loss=0.4124690468. Differences from stored losses are below the prespecified 1e-5 tolerance. Confusion counts and complete misclassified IDs agree (A:238; B:299).
- CBOW and SGNS exported vectors have 31,081 rows × 64 dimensions, unique token keys and finite values. Independent float64 calculations match all 49 in-vocabulary query rankings and 490 cosine values (the 50th query, `realm`, is explicitly OOV), excluding self/special tokens; per-query and aggregate means agree within 2e-6.
- CBOW and SGNS SimLex independently parsed: 680 evaluable, 319 OOV, Spearman 0.0934069972 / 0.1013327120 respectively. All source pairs were accounted for.
- For each available model, all 8,591 saved analogy predictions exclude A/B/C and correctness flags match target words; 100 seeded random analogies independently recomputed against the full vocabulary match. The remaining analogy searches were not independently recomputed in this first check.
- SGNS rejection sampler tested with a synthetic five-token distribution and 40,000 draws: positive contexts never sampled; empirical conditional probabilities agree with [0,0,0.25,1/3,5/12] within the predefined 0.02 tolerance. Synthetic data is used solely for this unit check, never for reported project experiments.

## Failed checks

None in the completed scope above.

## Warnings and pending checks

- Ordinary Skip-Gram and BERT were still in progress when this first check ran; their complete outputs have not yet been verified here.
- Test-set labels cover only finance (500), education (1,000) and entertainment (1,000), despite ten output classes. Test accuracy does not measure coverage of all ten categories; class support must remain explicit in the report.
- Full model training was not independently rerun. Checkpoint reload and evaluation consistency are independently verified; this does not establish exact training reproducibility across environments/GPU kernels.
- Student-ID-driven example selection is provisional at seed 42, as the user requested blank personal information. Reports must not describe it as the student-ID seed; fill-in/regeneration remains a personalization step.
- SGNS working source changes rejection sampling and padding loss versus the upstream example. The wrapper's phrase “implementation unchanged” applies to CBOW/ordinary Skip-Gram, not SGNS, and must not be propagated as an unqualified report claim.
- The SGNS rejection loop has no guard for a context that excludes every nonzero-support vocabulary entry. This is a general-purpose edge case outside the Reuters configuration, not a demonstrated issue in the completed run.

## Next step

Verify ordinary Skip-Gram and both BERT tasks once completed; then pass frozen artifacts to the separate Reviewer. This record does not sign off any ZIP or PDF.

## Completion addendum: ordinary Skip-Gram, BERT and isolated interpreter

The pending model checks above are now completed for the following successful runs:
`skipgram-20261129`, `bert-mrpc-mirror-20261129`, `bert-sst2-20261129`.
The failed direct-download run `bert-mrpc-20261129` was not treated as training success.

A new Python venv was created at `results/verification/check-20261129/venv` using `--system-site-packages`. It reuses the installed PyTorch/NumPy/SciPy environment; BERT additionally imports the project's frozen dependency directory. This verifies a fresh interpreter environment with separate prefix and offline loading, **not** a full dependency reinstall or clean-room training reproduction. Both commands exited 0:

```bash
/home/scarramcci/miniconda3/envs/NLP/bin/python -m venv --system-site-packages CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/venv
OPENBLAS_NUM_THREADS=4 CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/venv/bin/python -u CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/verify.py > CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/venv-stdout.txt 2>&1
OPENBLAS_NUM_THREADS=4 CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/venv/bin/python -u CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/verify_bert.py > CSC5010_Artificial_Intelligence/proj/results/verification/check-20261129/bert-stdout.txt 2>&1
```

`verify_bert.py` explicitly sets Hub/datasets offline mode and reads original cached Arrow files directly, without writing to data or checkpoint directories. The test requires distinct `sys.prefix`/`sys.base_prefix` and records both. Full evidence is in `bert-results.json`; the latest general checks are in `results.json`, with the first execution's `stdout.txt` retained and the later execution in `venv-stdout.txt`.

Additional passed checks:

- Ordinary Skip-Gram: 31,081×64 finite vectors; all 49 in-vocabulary KNN rankings and means, plus the explicit OOV record for `realm` among the 50 required queries; 680 SimLex pairs, 319 OOV and Spearman 0.1065892149; all 8,591 analogy flags/exclusions; 100 independently recomputed searches. Original log contains all ten completed epoch loss lines and saved-vector message.
- MRPC: final checkpoint reloaded on CPU with independent batch size 17. All 408 validation labels/predictions equal saved output. Accuracy 0.7034313725; positive-class F1 0.8180451128; independently recomputed loss 0.5812204036 matches within 1e-5. Confusion matrix exactly agrees. All five practical examples independently re-tokenized and re-inferred; texts, original training indices, true labels, predictions and correctness agree.
- SST-2: all 872 validation labels/predictions equal saved output. Accuracy 0.8417431193; positive-class F1 0.8476821192; loss 0.3854711321 matches within 1e-5. Confusion matrix and all five practical examples agree.
- Actual Arrow label metadata confirms MRPC 0=not_equivalent/1=equivalent and SST-2 0=negative/1=positive. Both final models have four encoder layers; history includes validation epochs 1 and 2. BERT current training source SHA-256 matches both successful runs' recorded source hash.
- Repeating the general checks in the new venv produced the same Transformer predictions, metrics, vector checks and synthetic numerical tests. No production source, original result, report or package was modified by the verifier.

**Technical status:** passed for the explicitly checked versions and coverage above. Remaining caveats are training not independently rerun, partial environment isolation, the three-class Transformer test support, and intentionally provisional personal-ID sampling. These do not authorize describing final ZIPs as reviewed: the separate Reviewer still needs to inspect actual candidate packages and reports.


## KNN OOV metadata correction

The source now explicitly exports `knn_evaluated=49` and `knn_oov=["realm"]`. All three regenerated evaluation files were checked against the new evaluation-source SHA-256 and the previously independently computed metrics. All numerical values are unchanged. The grand mean denominator is 49, not 50; 50 specified queries comprise 49 computed top-10 lists (490 cosines) and one OOV record. No vector or score is fabricated for `realm`. The initial test already skipped explicitly marked OOV entries and verified their absence from vocabulary; its console field `knn_queries: 50` denotes required input queries, not 50 computed rankings. Exact updated source and result hashes are in `results/verification/check-20261129/knn-oov-amendment.json`.
