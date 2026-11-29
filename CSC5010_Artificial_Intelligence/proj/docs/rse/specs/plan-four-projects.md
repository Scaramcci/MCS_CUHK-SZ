# Four AI projects: requirements and execution plan

Executor: /root (Planner, then Implementer / Report Writer). Date: 2026-11-29.
Scope: CSC5010_Artificial_Intelligence/proj only; master branch; personal fields blank; no upload.
No course/proj AGENTS.md or project README existed at intake. Original requirements remain unchanged.

## Requirements and acceptance
- P1/P2: projects1and2-details.pdf pp. 3–7 (inside Project1or2.rar): Reuters, teacher-linked CBOW / ordinary Skip-Gram / negative-sampling implementation, 64-dimensional vectors and ten epochs. Preserve upstream LICENSE and original source copies locally.
- Read Me.txt and evaluateCD.py: all specified 50 queries, ten neighbors each; per-query and grand mean; four random examples using student ID. Personal ID absent by user instruction: provisional seed 42 is explicitly marked and regeneratable.
- Project 1 and 2 Evaluations.pdf pp. 1–4; Yue Lin evaluation slides pp. 11–28: SimLex Spearman, 20 shared random pairs with CBOW and Skip-Gram discussion/comparison for EACH pair; analogy accuracy with OOV accounting, exclude A/B/C, ten random examples and 64-coordinate plots across semantic categories.
- P3: Project 3-theory-run-requirements1.pdf pp. 3, 18–22; Transformer3.pdf p. 1: THUCNews 45000/2500/2500, six epochs, raw task A vs punctuation-removal task B, no split overlap, loss/accuracy/confusion matrix, full output, all misclassified sentences and three examples of each directional difference with explanation.
- P4: NPL Project 4 tasks.pdf pp. 6–9 and Bert_how_to_run.pdf pp. 1–2: bert-mini, MRPC and SST-2, two epochs, final validation metrics, five examples per task, saved models, screenshots. Preserve provided learning rates, batch sizes and warmup. Report both accuracy and F1 for both tasks to cover contradictory metric prose. Confirm label names from actual dataset (SST-2 guide reverses labels).

## Implementation and checks
1. Extract all sources locally, record hashes and versions; audit data duplicates and source bugs. Independent Reviewer audits requirements concurrently.
2. Run original full-softmax CBOW and Skip-Gram through src/run_word2vec.py; preserve per-run checkpoints, command, hash and exit status. Add vector evaluation script with exact cosine/analogy/OOV checks.
3. Implement Transformer runner from supplied architecture with corrected head reshape and batch iteration. Use identical splits/seed/settings for A/B. Prevent cross-split content duplicates before both runs; disclose actual counts. Train six epochs, evaluate final epoch without test-driven selection.
4. Adapt BERT scripts for installed Transformers/Datasets APIs; actual public pretrained model and GLUE datasets only, never synthetic substitutes. Run both tasks for two epochs.
5. Independent Verifier tests algorithms and reloads checkpoints to recompute metrics; authors fix and return for verification.
6. Write English PDF reports and source, figures, actual captured output, code and run instructions. No made-up results. Assemble four ZIP candidates only after checks; separate independent Reviewer examines exact ZIP hashes and contents.

## Verification
Automated: known cosine/analogy cases; no self-neighbor; exact sample counts and no leakage; complete final batches; finite losses and vectors; prediction-derived metrics; checkpoint reload; zip integrity and manifest hashes. Visual: PDF formulas/figures, report pagination and real-output screenshots. Independent checks are distinct from author self-checks.

## Scope and remaining details
No GLoVe; no external submission; no paid compute. Reports default to English matching teacher materials. No filename/template/deadline supplied in current originals; use Project1_CBOW.zip etc. Personal ID seed remains provisional until filled. GPU is available outside sandbox (RTX 4090 Laptop, 16 GB); default sandbox cannot access driver. Skill branch suggestions yield to explicit master rule.
