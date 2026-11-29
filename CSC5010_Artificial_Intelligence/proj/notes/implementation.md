# Implementation and report handoff

Executor: /root. Date: 2026-11-29. Branch: master (explicit repository instruction). Scope: proj/ only; other concurrent course changes preserved.

## Completed work

- Read teacher originals, extracted RAR and inspected supplied programs. Preserved originals; official unrar was needed because 7z did not decode compressed entries and libarchive saw an embedded ZIP.
- Ran original CBOW/ordinary Skip-Gram for ten epochs; SGNS ten epochs with vectorized conditional negative sampling and padding masking. Reuters lowercase corpus, 64 dimensions, seed42; exported four-decimal .vec used for evaluation. Source LICENSE retained.
- Ran both Transformer variants six epochs. Fixed actual head-axis bug and full-batch iteration; removed overlapping cleaned texts while keeping test intact and common A/B records. Kept model width/head count etc. All measured outputs saved.
- Ran both BERT tasks two epochs. Updated removed metric API and Trainer keyword; actual public pretrained model and data. Official direct download failed; mirrored run succeeded. Failure evidence preserved.
- Evaluated full 680 covered SimLex pairs and 8591 covered analogy questions, with explicit OOV. KNN has 49 covered queries and realm OOV. Added explicit KNN coverage fields and regenerated deterministic evaluation summaries; core numeric results unchanged.
- Generated English report HTML/PDF, data-based figures and Chromium screenshots of saved stdout, with local home paths redacted only in presentation/package copies. Full original output remains local.

## Source changes versus originals

CBOW/Skip-Gram unchanged. SGNS collate is vectorized without changing conditional sampling distribution, and padded contexts are masked. Transformer head reshape transposes head and sequence axes correctly; DataLoader includes final partial batches; mean CE is weighted by sample count. BERT uses current datasets/transformers interfaces, explicit accuracy/F1, eval mode for saved-model demonstrations and deterministic seed.

## Actual execution

Python: /home/scarramcci/miniconda3/envs/NLP/bin/python. Each run uses src/run_word2vec.py MODEL --run-id MODEL-20261129, src/run_transformer.py --task A/B --run-id transformer-A/B-20261129, or src/run_bert.py TASK --run-id bert-mrpc-mirror-20261129 / bert-sst2-20261129. BERT used HF_ENDPOINT=https://hf-mirror.com. All successful run.json statuses and exit codes are recorded. Input manifest and environment JSONs accompany evidence. Training GPU required sandbox escalation; renderer likewise required permission to create Chromium sockets. No paid compute.

## Verification and limits

Independent executor /root/technical_verifier reloaded every classification checkpoint on CPU, with different batch sizes, and matched every prediction. Independently recomputed full covered KNN/SimLex, checked analogy exclusions and sampled exact retrieval. See notes/verification.md and results/verification/. New venv reused system dependencies, so this is not a claim of clean dependency reinstallation or independent full retraining.

## Final handoff

/root/requirements_reviewer independently reviews actual four ZIPs and their exact hashes after assembly. Personal name/ID are intentionally blank. KNN illustrated queries use temporary seed42 and require re-selection when student ID is supplied. realm OOV and test-class coverage are reported, not disguised. No Blackboard upload, commit, or push performed.

The two data-bearing original archives were already Git-tracked at intake. After SHA-256 verified complete copies under data/original_archives/, git rm --cached removed only their index entries. Original requirement archives remain intact; local .gitignore excludes them. This is staged tracking cleanup, not deletion of local files.

## Packaging correction

NLTK 3.8 uses the existing Punkt English tokenizer, whereas the initial README only named punkt_tab. The original English pickle files were copied into data/nltk/tokenizers/punkt and added to input-manifest.json. Package instructions now download both punkt and punkt_tab. This does not alter trained embeddings; the originally consumed tokenizer hashes are preserved. The Word2Vec wrapper docstring was clarified to distinguish SGNS edits, without changing execution. First candidate ZIPs are archived before rebuilding.

Final package cleanup: Project3 contains a derivative ZIP with only byte-identical original run.py for practical examples; no cached bytecode. Full original archive is untouched. Final candidates and their checksums are listed in results/package-self-check-final.json. All personal-ID choices remain explicitly provisional.
