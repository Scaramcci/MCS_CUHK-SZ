# Independent final package review

Reviewer: `/root/requirements_reviewer`. Date: 2026-11-29. Independent of implementation/report author `/root` and technical Verifier `/root/technical_verifier`. Scope: the four actual ZIP candidates below, their extracted files, the teacher requirements audited in `reviewer-requirements.md`, and `verification.md`. No implementation, report or submission file was edited by this Reviewer.

## Final readiness

- **Project 3 and Project 4: Ready within the user's explicit blank-personal-information scope.** Required experiments, reports, evidence and runnable source are present; final ZIP integrity and presentation checks pass. No upload has occurred.
- **Project 1 and Project 2: experiment/report/package checks pass; Blocked for unconditional school-submission readiness only by the outstanding student-ID-based example selection.** The user expressly permits personal details to remain blank, so these are deliverable blank-information candidates. However, teacher `Read Me.txt` and `evaluateCD.py` require the student ID to seed the four KNN examples. Current reports explicitly use provisional seed 42. Fill the ID, regenerate those four illustrations and their comments, rebuild, and review the changed pages before claiming unconditional Ready. No retraining is needed.

The latter is a known personalization dependency, not a missing experiment. This review does not treat a provisional seed as a student ID or imply teacher approval.

## Frozen reviewed versions

| Actual ZIP | SHA-256 |
| --- | --- |
| `submission/Project1_CBOW.zip` | `01f964131bf80b48b378728f558d8813920dcca371ecf6fbd66e96f2109aa1f4` |
| `submission/Project2_SkipGram.zip` | `cab97b0d905b2488fb3b34f72095d7ae760a0b7d08dffdcca4eee317e95c67a6` |
| `submission/Project3_Transformer.zip` | `9a1a2f42ca3d47c68a4ab35a9168bfbed865ae07b1e34837eb8470f547dfd012` |
| `submission/Project4_BERT.zip` | `ed08562ba1c3af5642b15056c12a2ba4c42181996c738c9fe46b7015837ecfe8` |

Independent extracted final copies and machine-readable checks: `results/review/final/`, especially `package-checks.json`. Earlier reviewed copies, PDF text and page renders remain under `results/review/Project*/`; their report bytes are identical to final candidates. All final `SHA256SUMS.json` entries match the corresponding file bytes. Every packaged file other than the manifest itself is covered; there are zero missing or extra manifest entries.

## Critical issues

None found in the checked final versions. No fabricated result was identified. Training/validation outputs, vector results and reported values agree with the recorded artifacts and the independent Verifier's specified checks. There are no credentials, local home paths, private course records, role notes, or unrelated caches in the final file inventory. Included public dataset sentences are project inputs/results, not the user's personal data.

## Major issues / remaining dependency

The student-ID KNN selection remains pending for Projects 1/2, as stated above. Other required project content is complete in the reviewed scope. The reviewer found no remaining algorithm, result/report mismatch, missing required experiment, broken asset reference or package-input omission.

The final package review relies on the separate Verifier for numerical correctness and inference reproduction. That verification independently reloaded all final classification models and checked every saved classification prediction, all covered KNN/SimLex metrics, analogy flags/exclusions and a 100-question retrieval sample per embedding model. It did not independently repeat full training or all 8,591 analogy retrieval searches. Its fresh venv reused existing dependencies; neither this review nor the reports claims a full clean dependency reinstall or exact independent retraining.

## Corrections checked during review

1. Initial Project 3 contained a full original Transformer ZIP with nested cached bytecode. Final candidate includes a clearly documented derivative ZIP containing only original `run.py`; its bytes match the original archive's `run.py`. The four dataset text inputs are independently included unchanged. The runner still finds its five practical examples without hidden external files. Original archive remains local and unmodified.
2. Word2Vec README initially listed Reuters and `punkt_tab` but omitted `punkt`, used by NLTK 3.8. Final README lists all three. Input manifest adds the actual tokenizer hash. Author's `results/local-tokenizer-check.json` records 54,716 Reuters sentences with NLTK search restricted to project data. This particular check is author self-check, not rebranded independent verification.
3. Word2Vec wrapper's first docstring was clarified. AST comparison after removing that docstring is identical between initial reviewed and final package versions. Model code, vectors and numerical evidence are unchanged.
4. KNN coverage metadata explicitly says 49 evaluated / one OOV (`realm`). The Verifier's addendum confirms all numbers unchanged. Report tables retain the OOV row and use the denominator 49.

## Submission checklist

| Requirement | Actual package evidence | Result |
| --- | --- | --- |
| CBOW ten-epoch Reuters training, exported 64D vectors | P1 `src/word2vec/cbow.py`, `checkpoints/cbow-20261129/cbow.vec`, run JSON/stdout; report pp.1,19–20 | Pass |
| Ordinary Skip-Gram and SGNS each trained/evaluated | P2 both sources/vectors, separate successful ten-epoch runs, full evaluations; report pp.1,26–30 | Pass |
| All 50 assigned KNN queries, top10, means and illustrated four queries | P1/P2 full `evaluation.json`; 49 covered×10 plus explicit realm OOV; four illustrations/model and comments | Pass for honest corpus coverage; student-ID personalization pending |
| SimLex Spearman and 20 paired interpretations | P1 pp.6–11; P2 pp.8–12; exactly20 CBOW paragraphs,20 Skip-Gram paragraphs,20 comparisons; full 680 covered/319 OOV data | Pass |
| Analogy accuracy,10 random examples and coordinate figures | P1/P2 full predictions,10 random cases/model,14 category plots/model with predicted/retrieved/target 64D coordinates | Pass |
| No GLoVe requirement | None included | N/A: explicitly excluded by teacher overview |
| Transformer six-epoch A/B comparison | P3 report pp.1–3, both histories, metrics, complete stdout | Pass |
| No shared cross-split contents | P3 common retained sizes 44873/2499/2500; deviation from original counts explained; independent Verifier checked exact and cleaned intersections | Pass |
| Test performance and confusion matrices | P3 pp.3–5; 90.48%/88.04%, full matrices; only3 represented test classes expressly disclosed | Pass |
| Both all-misclassified files and three directional examples each | P3 root `taskA.misclassified`, `taskB.misclassified`, full prediction records; pp.5–6 explain actual IDs 89/132/144 and7/109/118 | Pass |
| Practical examples and complete run output screenshots | P3 pp.6–13; both five supplied examples and six stdout screenshots | Pass |
| BERT-mini MRPC and SST2,2 epochs | P4 `src/run_bert.py`, both successful run histories; report pp.1–2 | Pass |
| Final validation metrics,not hidden-test claims | P4 MRPC70.34% / F1 .81805; SST2 84.17% / F1 .84768; labels/metric conflict documented | Pass |
| Five practical cases per BERT task and screenshots | P4 pp.2–8; exact teacher training indices and original labels/predictions; expressly distinguished from validation | Pass |
| Dependencies and needed runtime inputs | READMEs, pinned requirements, Word2Vec evaluation inputs/vectors, P3 data/minimal ZIP, P4 public model/data download code | Pass by static package inspection; network installation not repeated by Reviewer |
| HTML/PDF assets and presentation | PDFs20/30/13/8 pages; all71 pages rendered and visually reviewed; all HTML image paths exist | Pass |
| ZIP exact content / manifest / no caches | Four actual ZIPs independently extracted; all file hashes checked; nested P3 ZIP audited | Pass |
| Personal name and student ID | Intentionally blank per user instruction | Accepted scope; ID-driven KNN seed dependency remains |

## Evidence consistency and presentation

All71 PDF pages were rendered and visually reviewed: 20/30/13/8 pages. No clipped content, missing Chinese glyphs, overlapping text or broken graph legends were found. Final PDF/HTML/image bytes match the visually reviewed version. All HTML image references resolve (20/41/9/4 images). Package screenshots match the locally generated Chromium screenshots of the saved stdout viewer; complete console files equal original logs with only the declared home-path redaction. Reports clearly label these saved-output screenshots and retain actual unsuccessful predictions.

Detailed extracts/renders and checks are in `results/review/`; final manifest checks are in `results/review/final/package-checks.json`. No additional required minor correction remains. This review does not approve school upload. Any subsequent package change requires affected checks to be repeated.
