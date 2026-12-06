# Report evidence map

Report Writer / root. Inputs are the frozen protocol and completed formal-v1 experiment, independently checked by b9_verifier. All report/poster claims refer to this single model and task. Names, IDs and actual contributions are intentionally blank at the user's request. No public repository or course submission has been made.

| Claim | Evidence |
| --- | --- |
| Twelve formal runs, identical 626 steps / 10,000 examples / 303,166 nonpadding tokens / 20,000 response tokens | results/formal-v1-*/metrics.json; results/verification/pretrain/formal-twelve.txt |
| Exact 9,232,384 LoRA budget; adapter 9,249,716 (+0.188%) | Per-run budget.json, actual trainable count, src/protocol.py |
| All six means, both seeds, sample SD, memory/time | results/summary/summary.json, raw prediction SHA256s, report/results-table.tex |
| Late-layer gain +2/+3 correct; attention tie and MLP difference | results/summary/error-analysis.json, paired_comparisons |
| Adapter time reduction 39.1748%; Q memory reduction 17.4880%; Q time increase 26.5922% | Ratios of the corresponding mean values in summary.json |
| All adapted outputs valid; BASE/BASE-Q 616/866 strict format errors | Raw test records and summary.json |
| Post-hoc prefix diagnostic 812/872 and 772/872; adapted scores unchanged | src/analyze_format.py; results/summary/format-diagnostic.json; independent verifier diagnostic checks |
| Success/failure and both attention disagreement directions | Prespecified minimum-ID selection in src/analyze_cases.py; local_artifacts/cases.json; IDs 0,13,266,292 |
| Keyword slices 164 negation and 114 contrast examples | results/summary/error-analysis.json; definitions fixed in src/analyze_cases.py |
| Three checkpoint evaluations reproduce all 872 records each in a clean environment | results/verification/clean-eval-v1; notes/verification.md |
| Full independent retraining not performed | Explicit scope of verifier task; no extra formal training beyond 12 |
| Model/data and prior-method statements | notes/research.md; report/refs.bib |

Figure source: src/plot_allocation.py and src/summarize.py. The latter's final plotting-only update separates coincident annotations and adds the seed scatter plot; aggregation logic is unchanged. The first-label diagnostic was added after observing base format errors and is explicitly post-hoc, separate from the frozen primary metric.

The report uses the untouched course style with a document-level course footer override. Main text is five pages; references start on page six. The poster reproduces the sample's A2 portrait structure in LaTeX. A final independent Reviewer must inspect the exact assembled candidate rather than this map alone.

## Three-seed extension supersedes earlier headline values

Source: results/summary/summary.json (combined-v2), explicit run mapping configs/combined-v2.json. All old runs retain their original IDs and hashes. Per-method counts: LU 833/827/830; LA 829/831/829; LM 829/827/829; LL 835/830/827; QU 827/825/822; AB 830/833/827, each out of 872. Mean/SD use three seeds, ddof=1. The four LoRA means span 0.26758pp; LL-LU=0.07645pp. Paired counts and keyword slices: error-analysis.json. Format diagnostic: format-diagnostic.json. Adapter update-time reduction39.7777%, Q memory reduction17.4880%, Q time increase27.5303%; per-batch timing retained in summary.timing_by_batch. Combined synchronized updates4.06929h. The added seed was fixed after inspecting the first experiment; no stable allocation ranking or statistical significance claimed. All formal train/eval events are in the two queue directories.
