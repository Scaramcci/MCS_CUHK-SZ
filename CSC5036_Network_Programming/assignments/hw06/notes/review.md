# HW06 final submission review

Reviewer: `/root/reviewer`, 2026-12-06. Independent of Implementer, Report Writer and Verifier. Scope: required Parts 1–4 and the actual ZIP/extracted package; optional bonus excluded explicitly.

## Critical issues

None found. The package contains no PEM/private key, caches, internal role notes or unrelated artifacts. Required student configuration and measurement metadata are included as requested by the teacher.

## Major issues

None found. All required deliverables and analyses are present. The use of a classmate account is disclosed with TA permission reported by the student; this review relies on that user confirmation and does not independently establish TA approval.

## Minor issues

No required changes. The report labels causal explanations as hypotheses and distinguishes the sampled crossover interval from an exact crossing. Optional bonus sections correctly state not attempted.

## Submission checklist

| Requirement / check | Result |
|---|---|
| Actual `submission/226040255_hw6.zip` and extracted `submission/226040255_hw6/` inspected | Pass; 24 files, 575674 bytes ZIP |
| ZIP entries, extracted files and working sources byte-identical | Pass, every file |
| Six collective implementations correspond to independent local verification | Pass; all recorded source hashes equal the package |
| Teacher network, benchmark and tests unchanged | Pass; compared with original `Assignment-6.zip` |
| Required dependencies/configuration and exact root layout | Pass |
| Ping-pong raw CSV | Pass; eight sizes and complete client measurement evidence |
| N=4 and N=8 CSVs | Pass; 44 rows each, four algorithms × eleven sizes, 64 B–64 MiB |
| Five exact required PNG names | Pass; visually inspected all five actual packaged images, readable axes/legends/curves |
| All original report section headings preserved | Pass; exact heading-list comparison with original template |
| Fitted alpha/beta and fitting method | Pass; 93.25 us and 2.493977 ns/byte, consistent with independent recalculation |
| Broadcast ratios, discussion and >30% anomaly | Pass; report values agree with actual data/model |
| Allreduce theory overlay, crossing and >30% anomalies | Pass; measured crossing bracket and theoretical thresholds correctly distinguished |
| Independent verification | Pass; `notes/verification.md`, local-v1 and ec2-v1 evidence reviewed |
| Bonus | N/A; optional, not attempted |
| Private keys and unrelated files excluded | Pass |
| Blackboard upload | Not performed; outside review scope |

Independent verification establishes local algorithm correctness (71 teacher assertions with isolated local port adaptation plus additional TCP cases), unchanged implementation hashes, complete real EC2 run evidence, independent model recalculation, and byte-identical reproduction of required figures. The author additionally ran the unmodified teacher suite on EC2 with 71 passes; the Verifier reviewed this log rather than claiming to have rerun it. The preserved failed N=8 startup and post-measurement ping-pong second-connection exception are accurately explained in verification notes and do not substitute for the selected successful datasets.

## Final readiness

**Ready for user submission — required Parts 1–4.** No unresolved Critical or Major issues were found in the inspected version. This does not mean Blackboard submission or teacher acceptance.

ZIP SHA-256: `9f0512384c9dd47a174ef5786a76c4f8341e81b5b6c696c5d02417c0fa14ff8c`.

Per-file manifest: `results/submission-manifest.json`. Reviewed package paths: `collective/*.py` (6), `network/*.py` (2), `benchmark/*.py` (4), `tests/test_correctness.py`, `config/my_config.py`, `requirements.txt`, `report.md`, three `raw_data/*.csv`, and the five mandated `plots/*.png`. Any package change invalidates this version-specific approval until reviewed again.
