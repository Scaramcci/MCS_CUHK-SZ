# CSC5036/CSC4303 Assignment 6: Collective Communication (12 + 4 bonus points)

**Available from December 1, 2026. Due Sunday, December 13, 2026, at 23:59 (UTC+8).**

---

## Overview

In this assignment you will implement six collective communication primitives
and measure their performance on real EC2 instances. You will compare the measured performance of the algorithms and use the
lecture's cost model to explain their differences.

You will implement:

1. **Tree broadcast** — binary-tree dissemination (log₂N steps)
2. **Scatter** — root splits data into N chunks, one per rank
3. **Gather** — inverse of scatter, root collects from all ranks
4. **Tree reduce** — binary-tree reduction (bottom-up sum)
5. **Tree allreduce** — tree reduce followed by tree broadcast
6. **Ring allreduce** — reduce-scatter followed by allgather

Two reference implementations (`naive_broadcast` and `naive_allreduce`) are
provided so you can study the Comm API before tackling the tree/ring variants.

Benchmark the broadcast and allreduce algorithms on EC2 with 4 and 8 ranks,
using one EC2 instance per rank. Analyze your results using the α + nβ model
from lecture.

---

## Getting Started

### 1. Fill in your config

Edit `config/my_config.py` with your student ID and EC2 private IPs.

### 2. Implement the algorithms

Fill in the TODO sections in:

- `collective/broadcast.py` — `tree_broadcast()`
- `collective/scatter.py` — `scatter()`
- `collective/gather.py` — `gather()`
- `collective/reduce.py` — `tree_reduce()`
- `collective/allreduce.py` — `tree_allreduce()` and `ring_allreduce()`

Each function has a docstring explaining the algorithm and API.
Use the provided `Comm` API (`rank`, `size`, `send`, `recv`, `sendrecv`, and `barrier`).

### 3. Install dependencies

Run these commands from the starter directory in a Bash-compatible terminal.
On Ubuntu or Ubuntu on WSL, install `python3-venv` first if `venv` is unavailable.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

### 4. Test locally

```bash
python3 -m pytest tests/test_correctness.py -v
```

This runs multi-process tests on your local machine (no EC2 needed).

### 5. Set up EC2

See `AWS_SETUP.md` in `Assignment-6.zip` for the AWS Academy Learner Lab procedure.
Use `t3.small` instances in one Availability Zone for both runs. Keep the
instance type and CPU credit mode consistent across all ranks and node counts.
Record your setup and fit α and β with measurements from those instances.
If the lab quota or instance availability blocks the setup, contact the TA
with the console error.

### 6. Collect measurements on EC2

Follow the AWS guide to run the two-instance TCP ping-pong and the collective
benchmark for `N=4` and `N=8`. Download the three CSVs from EC2 into your local
`raw_data/` directory. Each collective timing round records the maximum
elapsed time across ranks. Synchronization and timing collection are outside
the timed calls. The plots use the minimum of these per-round times.

### 7. Generate plots locally

```bash
python3 benchmark/fit_pingpong.py raw_data/pingpong_*.csv
python3 benchmark/plot.py raw_data/benchmark_*.csv --alpha-us <your_alpha> --beta-ns <your_beta>
```

Replace the placeholders with your fitted numbers. Pass one benchmark CSV per
node count. If you repeated a run, pass the chosen N=4 and N=8 CSV paths
explicitly. The plotting command produces a separate set of figures for each N.

### 8. Write your report

Complete the supplied `report.md` template covering all required parts below.

---

## Grading Rubric (12 + 4 bonus)

### Part 1: Correctness (5 points)

Your code must pass the autograder:


| Component        | Points |
| ---------------- | ------ |
| `tree_broadcast` | 1.0    |
| `scatter`        | 0.5    |
| `gather`         | 0.5    |
| `tree_reduce`    | 0.5    |
| `tree_allreduce` | 1.0    |
| `ring_allreduce` | 1.5    |


We will run `pytest tests/test_correctness.py` with N ∈ {2, 4, 8} and
various message sizes.

### Part 2: α/β Measurement (2 points)

Using `benchmark/ping_pong.py` on your EC2 instances:

1. **(0.5 pt)** Run ping-pong and include the raw CSV in `raw_data/`.
2. **(1.5 pt)** Fit α (per-message latency) and β (per-byte cost) from your
  data. Show your fitting method (e.g., linear regression on RTT vs size).
   The provided script estimates (2α) from the minimum RTT of the smallest
   probe, then fits the slope (2β) over all sizes with that intercept fixed.
   Report α in μs and β in ns/byte. Explain whether the values are reasonable
   for your instance type and network setup.

### Part 3: Broadcast Analysis (2 points)

1. **(0.5 pt)** Benchmark data: naive vs tree broadcast, N ∈ {4, 8},
  message sizes 64 B–64 MiB (≥8 log-spaced points). Include CSV.
2. **(1.0 pt)** Plot: log-log time vs message size, both algorithms on one
  figure. Discuss: does tree always beat naive? By how much? Does the
   measured time ratio (tree / naive) match the theoretical ⌈log₂N⌉ / (N−1)?
3. **(0.5 pt)** Anomaly hunt: identify ≥1 data point deviating >30% from
  the cost-model prediction. Report the point quantitatively (size, measured
   time, predicted time, % deviation). Propose a hypothesis (TCP slow start,
   OS scheduling, MTU boundary effects, etc.).

### Part 4: Allreduce Analysis (3 points)

1. **(0.5 pt)** Benchmark data: tree vs ring allreduce, N ∈ {4, 8},
  message sizes 64 B–64 MiB. Include the CSVs.
2. **(1.5 pt)** Plot with theory overlay: measured times AND α+nβ predictions
  (using YOUR fitted α, β) on the same figure.
  - Where does a crossover occur in your measurements, if one appears?
  - How does that compare with the theoretical prediction?
  - What does the model predict for large messages? Explain using per-step data volume.
3. **(1.0 pt)** Anomaly hunt: same as Part 3. Find ≥1 anomalous point,
  quantify deviation, propose hypothesis.

### Part 5: Bonus — Distributed SGD (4 points)

Implement distributed SGD for MNIST using your `ring_allreduce`.
See `bonus/distributed_sgd.py` for the template.

1. **(2 pt)** Working distributed training on 4 nodes, correct gradient
  averaging, convergence to ≥95% test accuracy.
2. **(1 pt)** Communication breakdown: the template prints per-epoch
  `compute%` and `comm%`. Report these numbers and explain: where is
   the bottleneck? How does the gradient size (~800KB for this model)
   relate to the allreduce times you measured in Part 4? What would
   happen if the model had 10× more parameters?
3. **(1 pt)** Scaling analysis: how does time-to-accuracy change with
  N ∈ {1, 2, 4}? Is it linear speedup? Why or why not? (Hint: think
   about how communication overhead changes with N.)

---

## Deliverables

Upload a single `<Your_ID>_hw6.zip` to **Blackboard → Assessment Scheme → Assignment 6**.
Replace `<Your_ID>` with your student ID, for example, `123456789_hw6.zip`.
Keep the relative paths shown below. Include your completed code and the
listed starter files so that the grader can run the tests from the extracted
submission. Keep SSH private keys and AWS credentials outside your submission.

The ZIP must contain:

```
collective/                     (keep all supplied files and complete the TODOs)
network/                        (supplied communication layer and launcher)
benchmark/                      (supplied measurement and plotting scripts)
tests/                          (supplied correctness tests)
requirements.txt
raw_data/
├── pingpong_*.csv
├── benchmark_N4_*.csv
└── benchmark_N8_*.csv
plots/
├── pingpong_fitting.png
├── broadcast_comparison_N4.png
├── broadcast_comparison_N8.png
├── allreduce_theory_N4.png
└── allreduce_theory_N8.png
report.md                       (use the provided template)
config/my_config.py
bonus/distributed_sgd.py        (optional)
```

> **Important:** Use the provided `report.md` template. Do not rename section
> headers or image filenames — they are used for grading. Place all plots in
> the `plots/` directory with the exact filenames shown above.

---

## Academic Integrity

- You may use AI tools to help understand algorithms and debug code.
- Your benchmark data **must** come from your own EC2 instances. CSV files
from `benchmark/run_benchmark.py` contain metadata (timestamps, UUIDs, instance
info) that support verification.
- Your analysis and anomaly hunts must reference your own plots and data.

---

## Provided Files


| File                         | Description                              |
| ---------------------------- | ---------------------------------------- |
| `network/comm.py`            | TCP communication layer (DO NOT MODIFY)  |
| `network/launcher.py`        | Multi-node SSH launcher                  |
| `benchmark/ping_pong.py`     | Latency/bandwidth measurement            |
| `benchmark/fit_pingpong.py`  | α/β fitting + ping-pong plot generation  |
| `benchmark/run_benchmark.py` | Benchmark driver with run metadata  |
| `benchmark/plot.py`          | CSV → PNG plotting                       |
| `tests/test_correctness.py`  | Local autograder                         |
| `config/my_config.py`        | Student config template                  |
| `report.md`                  | Report template (fill in, do not rename) |
| `AWS_SETUP.md`               | EC2 setup guide                          |


---

## Quick Reference: Cost Models


| Algorithm       | Cost                                         |
| --------------- | -------------------------------------------- |
| Naive broadcast | (N-1) · (α + nβ)                             |
| Tree broadcast  | ⌈log₂N⌉ · (α + nβ)                           |
| Scatter         | (N-1) · (α + n/N · β)                        |
| Gather          | (N-1) · (α + n/N · β)                        |
| Tree reduce     | ⌈log₂N⌉ · α + ⌈log₂N⌉ · nβ + ⌈log₂N⌉ · nγ    |
| Tree allreduce  | 2⌈log₂N⌉ · α + 2⌈log₂N⌉ · nβ + ⌈log₂N⌉ · nγ  |
| Ring allreduce  | 2(N-1) · α + 2 · (N-1)/N · nβ + (N-1)/N · nγ |


Where:

- α = per-message latency (fixed overhead per send/recv)
- β = per-byte transfer cost (network)
- γ = per-byte computation cost (reduction operation, e.g., addition)
- n = message size in bytes, N = number of processes

> **Note:** In practice for part 1 to part 4 γ ≪ β — computation is much cheaper than network  
> transfer. For your plots and analysis you may simplify by dropping γ.

