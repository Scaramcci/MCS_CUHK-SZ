# Research: teacher programs and runtime

/root, 2026-11-29; read-only inspection before implementation. Scope: requirements and provided code, plus teacher-linked Word2Vec repository.

## Findings
The teacher scripts are runnable model demonstrations, not complete evaluation/report pipelines. `src/word2vec/cbow.py` and `skipgram.py` implement full-softmax models with 64 dimensions, ten epochs, batch 1024, Adam 0.001, all Reuters sentences, lowercasing and context radius two. The teacher-linked repository is https://github.com/HIT-SCIR/plm-nlp-code ; source copies and LICENSE are retained. Original RAR was extracted with official unrar 7.23 because installed 7z did not support its compressed entries and libarchive incorrectly identified an embedded ZIP.

`requirements/TransformerALL.zip` contains six-epoch code and 50000 records. Original `utils.py` computes residual batches using modulo n_batches rather than batch_size. Original attention reshapes B,L,H,D directly to B*H,L,D without transposing heads, mixing positions. Both require explicit corrected working copies. Dataset has duplicates and cross-split shared titles; priority is the teacher's explicit leakage prohibition. Preserve test, then dev, then train; use a single common partition for both preprocessing experiments.

`requirements/mrpc.py` and `sst2.py` use removed datasets.load_metric API and older evaluation_strategy keyword. Both initialize bert-mini, run two epochs and save/reload the model. Use current compatible APIs and locally computed accuracy/F1. Validate the true dataset label names because PDF SST2 prose is reversed. The provided practical examples are training examples, so label them demonstrations rather than held-out evaluation.

## Runtime and provenance
NLP conda environment has PyTorch 2.14.1+cu130, NumPy/SciPy/NLTK; GPU access requires sandbox escalation. Confirmed RTX 4090 Laptop, 16 GB. Additional dependencies live in ignored project local_artifacts. Data and model files live in ignored data/checkpoints. Capture exact commands, versions, SHA-256 and exit statuses; never infer completion from a launch.

## Handoff
Proceed under notes/plan.md and docs/rse/specs/plan-four-projects.md. Independent requirements reviewer is /root/requirements_reviewer. Individual student ID is intentionally blank; provisional example selection seed 42 must be disclosed and is not a fulfilled ID-specific requirement.
