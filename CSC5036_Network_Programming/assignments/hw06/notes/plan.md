# HW06 implementation and evidence plan

Executor: /root (Planner/Implementer), 2026-12-06. Work only in hw06 on master.
User authorized completion of mandatory Parts 1–4; bonus remains optional and is not in the initial scope.
Original inputs: Assignment-6.md and immutable Assignment-6.zip; working copy: src/Assignment-6.
User confirmed TA permits running these experiments in a classmate account (chat 2026-12-06).

## Findings and design
Comm sends framed bytes on persistent TCP sockets; network/comm.py must remain unchanged.
Tree broadcast uses descending powers of two with relative root indexing; tree reduce uses ascending powers.
Scatter/gather use absolute rank order even with nonzero root. Empty bytes and size=1 return normally.
Allreduce copies its input; tree combines reduce and broadcast, ring uses sendrecv to avoid deadlock.
Ring phase 1 adds incoming chunks; phase 2 replaces chunks. Arrays are float64 and divisible by rank count.
Teacher tests cover ranks 2/4/8 and nonzero roots; independent verification should add size=1, odd rank counts, repeated calls, and input preservation.

## Required stages and acceptance
1. Fill six TODOs only in collective/*.py, preserve teacher network, benchmark, tests and report headings.
2. Install numpy/pytest/matplotlib in isolated venv. Run `python -m pytest tests/test_correctness.py -v` from working copy; retain raw output and source hashes. Independent Verifier checks current version.
3. Connect the eight supplied t3.small instances in us-east-1a; record private address mapping, OS, dependencies, instance metadata and CPU credit mode when available. Never copy PEM into work products or remote machines.
4. Run supplied ping_pong.py on two hosts, then run_benchmark.py with N=4 and N=8, one host per rank, unchanged 11 sizes and timing rules. Preserve original CSV and logs locally, hash source and data, do not fabricate missing runs.
5. Run fit_pingpong.py and plot.py using the selected CSVs and fitted alpha/beta. Quantify broadcast and allreduce anomalies >30%, measured speed ratios, crossover and asymptotic costs. Complete the original English report template.
6. Assemble exact required files into submission only after checks; independent Reviewer (different from Verifier) checks actual ZIP, evidence and report.

## Limits and data handling
No credentials or personal metadata committed. Config identifying fields and operational host lists remain local, but completed config is included in the local school submission.
CSV files and submission ZIP stay local under repository ignore rules. No Blackboard upload, Git commit/push, new cloud resources, or account changes.
Connection errors are recorded separately and never treated as successful measurements.
