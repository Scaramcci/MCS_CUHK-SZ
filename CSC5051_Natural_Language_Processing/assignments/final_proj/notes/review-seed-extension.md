# Independent review: third-seed extension

Date: 2026-12-05. Reviewer: `/root/b9_reviewer`, independent of the author and this round's Verifier. Scope: preliminary review of the authorized six-run seed-3407 extension, its explicit combination with the original twelve runs, and reproducibility documentation. Only this note and `results/review/seed-extension/` are review outputs. No training or candidate assembly was performed by this Reviewer.

## Inputs and requirement basis

Read `notes/next-round-plan.md`, `notes/verification-seed-extension.md`, the current standalone guide, original/extension/combined configs, queue, reproduction wrapper, packaging and relevant aggregation/replay logic. Reviewed hashes are recorded in `results/review/seed-extension/preliminary-inputs.json`. Branch is `master`; existing work was preserved. Teacher requirements remain those previously read directly in the guide pp. 4–6 and B9 p. 22. A third seed enhances the existing at-least-two-seed requirement; it is not an added teacher mandate.

The independent Verifier reports executed isolated synthetic tests for queue ordering/fail-fast behavior, complete run mappings, rejection of config drift and duplicate seeds, three-seed sample SD, plot inclusion, mapped replay and actual utility packaging. These are credible tool-behavior checks with retained test evidence; they do not establish new GPU results or certify an actual candidate.

## Critical issues

None found in the inspected scope. No new publication/submission action is proposed. Member information remains intentionally blank. Old results and their configurations remain distinct from new runs.

## Major issues

No execution-blocking scope or method discrepancy found. Parsed configuration comparison confirms only `seeds` changes, from `[42, 2026]` to `[3407]`. The combined manifest explicitly maps six methods across the three seeds, retaining original controls. Aggregation checks each original config and permits only the seed-list difference. The queue performs all six trainings before six evaluations and skips new baseline controls; failure stops further launches.

Final formal results and the new exact candidate remain pending. This preliminary review does not approve their correctness or readiness.

## Documentation fixes before final candidate

1. **Distinguish original-evidence and fresh-reproduction prefixes.** The full clean reproduction example creates summary prefix `reproduction-v2`. Later recorded-replay and format-diagnostic examples use `combined-v2`, which asserts a different summary prefix and fails after that full reproduction. Show the matching fresh prefix (or omit replay's optional prefix) and explicitly label `combined-v2` commands as operating on original experiment evidence. The separate “when original run directories ... are available” aggregation section already makes that distinction correctly.
2. **Update the static-prose reminder with the final report.** It currently says prose/poster retain `formal-v1` findings. After the three-seed rewrite, say they retain the bundled reported results or `combined-v2` findings. Preserve the warning that new training can change numbers and that generated tables/figures do not automatically rewrite prose.

Both points were sent to the author. They do not require interruption or repetition of authorized training. Existing two-seed headline numbers and uncompleted result-dependent text are treated as draft material, not as new results or final claims.

## Final-review checklist

- Verify six new training and six evaluation completions, with original-code/data identity, equal budgets/exposures, full transferred evidence and no replacement of prior runs.
- Require exactly eighteen adapted results plus the two reused base controls; verify every displayed mean and sample SD over three seeds.
- Preserve the explicit fact that seed 3407 was added after viewing the initial results. Do not describe this as a new blind benchmark or choose conclusions before seeing the third seed.
- State cross-date/shared-GPU timing conditions; inspect any new resource percentages and avoid interpreting shared-machine timing as universal speedup.
- Reconcile report, poster, pitch, README, diagnostic and cases with the actual merged summary. Keep seed-42 case selection fixed and post-hoc label diagnosis separate from the frozen primary score.
- Check the actual new PDF layout with its extra seed column, chart ranges/labels, report page limit, poster text and approximately four-minute pitch.
- Inspect the exact new package and ZIP, all hashes and lightweight evidence, pinned dependencies/input access, safe contents and executable documentation. Preserve the reviewed V3 history.

## Current readiness

**Not ready — preliminary stage.** The authorized experiment scope and inspected tooling match the plan. Formal extension results, updated presentation/report and actual new package inspection are still outstanding. The two documentation fixes above should be included before freezing that candidate. Member details and any later public-repository publication remain user-deferred actions; no upload or publication is claimed.

# Actual candidate review — V4 (2026-12-05)

Reviewed `submission/b9-v4/` and its ZIP, archive SHA-256 `ab09feaf9d2300db4bba512f50ab8c77e26d2c373ca399a60657dba8c27b3a5f`. All 198 manifest entries and all 199 ZIP files match actual bytes, with unique safe archive paths. Every packaged result file matches its local original. Full file inventory, hashes and scoped safety scan results are saved in `results/review/seed-extension/final/package-integrity.json`. No credential-shaped string, private key, disclosed server IP or home path was found in the inspected text. The inventory contains no raw datasets/predictions, model weights, caches or internal role notes.

The preliminary reproduction-prefix and static-prose findings are closed. The guide now selects replay from the current summary, distinguishes the original combined prefix from a fresh reproduction, and explains that regenerated plots/tables do not automatically rewrite the bundled prose.

## Numerical and methodological review

Independently recalculated all six mean accuracies and sample standard deviations from the eighteen integer correct counts, plus mean training time and memory. These agree with the actual tables, abstract, poster and pitch. The means ± sample SD are L-U 95.18 ± 0.34%, L-A 95.15 ± 0.13%, L-M 94.99 ± 0.13%, L-L 95.26 ± 0.46%, Q-U 94.57 ± 0.29%, and A-B 95.18 ± 0.34%. The text accurately reports L-L's paired changes of +2, +3 and −3 and the four-LoRA mean range of 0.27 percentage points. The earlier consistent-gain interpretation has been replaced throughout with seed-dependent ordering and scoped resource choices.

The 39.8% adapter update-time reduction and 17.5% QLoRA memory reduction agree with the summary. Original versus added-batch timings are shown explicitly, preserving the observational shared-GPU interpretation. Methods, exact budgets, final-checkpoint policy and strict scoring remain unchanged. Third-seed addition after examining the first round is explicit in abstract, setup, poster and pitch. No blind-test or statistical-significance claim is made. The original seed-42 cases and separate post-hoc format diagnostic remain correctly identified.

Reviewed independent Verifier evidence covering all six added training records, 62 added checkpoint files, merged eighteen-run statistics, twenty outputs with 17,440 prediction records, queue chronology, input hashes, paired/slice/format analysis and three actual clean-environment seed-3407 replays. The report accurately describes six representative checkpoint replays across seeds 42 and 3407, not full independent retraining. This Reviewer did not run GPU training or inference.

## Actual document and reproducibility checks

Visually inspected every report page and the entire poster. Report: five main-text pages plus one references page. Poster: one A2 portrait page. Tables, equations, references, contribution blanks, title and body are legible without clipping. The three-seed table fits the text area. The approximately 500-word main pitch (522 whitespace words including its introductory instruction) has consistent claims; its four-minute timing is explicitly a rehearsal target, not a measured performance.

Copied candidate report sources into the review output directory and independently rebuilt both PDFs with `latexmk`. Both succeeded; extracted text is identical to the actual candidate PDFs. Final logs contain no unresolved references or overfull boxes. Poster math has the same nonblocking font-substitution warnings as previously reviewed. Rebuild logs and `rebuild-checks.json` are retained. Packaged source AST parsing and both protocol unit tests passed. Full reproduction utility behavior was independently tested by the Verifier; no fresh eighteen-run retraining was performed by this Reviewer.

### Minor finding returned to author

Figure 2's collision-free labels are vertically displaced enough to make their association with the points unclear (for example L-M text around 94.6 for a point near 94.99, and L-L around 95.5 for a point near 95.26). Requested thin leader lines or an unambiguous legend. This is a graphical association issue, not a numerical error. All remaining inspected pages and the poster pass. The author is preparing a new candidate for this isolated fix; V4 is therefore not the final approved local artifact.

# Final decision — actual V5 candidate

Candidate: `submission/b9-v5/` and `submission/b9-v5.zip`.
ZIP SHA-256: `4e00087fc009348ce00e2e098735594d429be9357cb850d436db40fdbdb27d21`.

Independently checked all 198 manifest entries and all 199 ZIP files against the candidate directory. Full evidence is `results/review/seed-extension/final/package-integrity-v5.json`. The only source-code change from V4 is the Matplotlib annotation's thin, same-colour leader line; there is no changed numerical expression, input record, summary or prose. Regenerated PDFs/figures are the other changed artifacts. Report and poster extracted text is unchanged.

Visually inspected the actual V5 report page 4: the leader lines clearly connect displaced labels to their points, closing the returned graphical-association finding. Raster comparisons show that report pages 1–3 and 5–6 and the entire poster are pixel-identical to the fully inspected V4 versions (`v5-render-comparison.json`). Thus every actual V5 page is covered, with page 4 checked directly and all others confirmed identical to inspected renders. The V4 independent PDF rebuild and method/document checks remain applicable; the V5 source diff is confined to annotation drawing.

## Critical issues

None in the reviewed local artifact. The exact tree/ZIP is coherent, measured results are traceable, and no inspected file introduces a fabricated result, credential or unrelated private material.

## Major issues

No unresolved technical, methodological, report-consistency or package-completeness issue remains. The three-seed ranking and post-hoc extension are represented accurately. Independent verification covers the claimed execution and evaluation scope. Full independent retraining remains unperformed and is not claimed.

## Minor issues

No unresolved requested correction. Nonblocking poster font-size substitutions persist without visual damage. The presentation duration is a rehearsal estimate; the team should rehearse aloud before the live presentation.

## Submission checklist

| Requirement | Actual V5 evidence | Status |
|---|---|---|
| B9 four fixed-budget LoRA allocations | Configs, unchanged protocol, budgets, report methods | Pass |
| LoRA/QLoRA/adapter comparison | Six methods, eighteen training records, twenty evaluations | Pass |
| Repeated seeds and matched evaluation | Three explicit mapped seeds, shared split/budget, final checkpoints | Pass |
| Accuracy/variance/memory/time | Main table, figures, integer counts and complete light evidence | Pass |
| Transparent extension and timing scope | Abstract/setup/poster/pitch; date-separated timing | Pass |
| Success/failure and diagnosis | Fixed seed-42 cases and separate post-hoc format analysis | Pass |
| English course-style report and page limit | Five main pages plus one reference page | Pass |
| Course-template poster | Actual one-page A2 PDF, question/baseline/results/scope | Pass |
| Four-minute pitch preparation | Main script plus shorter/extended versions and recorded replay | Pass as artifact; live rehearsal/presentation pending |
| Reproduction and traceability | Standalone guide, pinned inputs/lock, two-batch wrapper, manifest, 38 run evidence sets and queue records | Pass within documented data/checkpoint regeneration scope |
| Actual ZIP content and hashes | 198 manifest entries plus manifest, every ZIP entry compared | Pass |
| AI disclosure | Report and poster | Pass |
| Member identity, IDs and actual contribution | Intentional blank fields | User deferred |
| Public GitHub repository | Explicitly not published | User action/authorization pending |
| Registration, presentation and school submission | No claim of completion | Team actions; not checked |

## Final readiness

**Blocked for school submission; local technical/artifact review of V5 passed.** The authorized six-run extension and its resulting deliverables are complete within the checked scope. Member fields and actual contributions remain blank by explicit user instruction, and public-repository publication is outside this round's authorization. These deferred submission items prevent an overall Ready declaration; they are not experimental failures. No commit, push, publication or school upload was performed by this Reviewer. This conclusion applies only to the exact V5 SHA above; later artifact changes require affected checks and package integrity review again.
