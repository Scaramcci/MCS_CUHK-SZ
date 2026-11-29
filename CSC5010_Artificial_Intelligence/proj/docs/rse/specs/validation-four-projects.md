# Validation against plan-four-projects.md

Date: 2026-11-29. Repository base commit: 0dd6fe7; new task files are uncommitted on master. /root performed artifact self-checks; independent numerical validation is authored by /root/technical_verifier in ../../../notes/verification.md. Independent final-package review is authored by /root/requirements_reviewer in ../../../notes/review.md when complete.

## Implementation status

All seven requested/model-specific training runs completed: CBOW, ordinary Skip-Gram and SGNS (ten epochs each), Transformer A/B (six each), BERT MRPC/SST2 (two each). Four English reports and actual saved-output screenshots generated. Full figures and model evaluation outputs exist. Data-bearing archives/weights remain local.

## Fresh self-checks

- Every final ZIP passes zipfile.testzip(). Its entries exactly match SHA256SUMS.json plus the manifest itself; every entry digest was recomputed.
- All packaged Python sources parse successfully. No __pycache__ or .pyc entries are included. The P3 nested source ZIP contains only original run.py, byte-identical to the teacher archive; full original remains intact locally.
- Each HTML image reference resolves; PDF first-page rendering checked by /root, full-page visual review independently performed by Reviewer.
- Restricted nltk.data.path to project data/nltk only and loaded 54,716 Reuters sentences successfully, proving no home-directory tokenizer fallback is needed. The consumed Punkt English files are hashed in input-manifest.json.
- New, nonignored task files contain no file above 10 MiB. Generated Word2Vec vectors are about 15 MiB each and deliberately packaged as the teacher-requested learned embedding output; they and all ZIP candidates are local/ignored. The larger Project2 ZIP contains both ordinary and negative-sampling vectors.
- Git index contains only the deliberate removal-from-tracking of two data-bearing originals for this task. Both original files and SHA-256-identical local backups remain present. No commit/push performed; concurrent other-course edits untouched.

## Independent technical evidence

Read the independent verifier's actual recorded results: all Transformer and BERT predictions match checkpoint reload inference, including five BERT examples per task. Transformer cross-split overlap is zero after common filtering. Word2Vec coverage, neighbor values, rank correlations and sampled analogy retrieval were independently checked. KNN coverage wording was corrected to 49 covered queries + realm OOV and 490 cosine scores. No full independent retraining or all-dependency clean-room installation is claimed.

## Changes and remaining personalization

The original teacher dataset contains cross-split duplicates; common deduplication yields 44873/2499/2500. Test classes are only Finance/Education/Entertainment. These differences and actual outcomes are disclosed. Unavailable realm is not given fabricated neighbors. Name and student ID intentionally remain blank. Four Word2Vec examples use provisional seed42; the student-ID requirement needs reselection after that information is filled. No upload is authorized or performed.

## References

[Plan](plan-four-projects.md), [Implementation](implement-four-projects.md), [Independent verification](../../../notes/verification.md), [Final package self-check](../../../results/package-self-check-final.json).
