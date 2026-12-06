# CSC5036/CSC4303 Assignment 6 — Report

## Part 2: Alpha/Beta Measurement (2 points)

### 2.1 Raw Data (0.5 pt)

Eight t3.small instances in us-east-1a were used, one instance per rank, with Unlimited CPU credit mode on all instances. N=4 uses the first four instances of the N=8 configuration. The experiments were run in a classmate's account with TA permission reported by the student. Traffic between instances uses private IPv4 addresses.

Ping-pong ran between ranks 0 and 1 (172.31.24.12 and 172.31.31.2). The included `raw_data/pingpong_20261206T110449Z.csv` contains eight sizes from 1 B to 16 MiB, using the supplied script's three warmups and 100, 30, or 10 measured rounds depending on size. All client measurements completed.

### 2.2 Fitting Method and Results (1.5 pt)

![Ping-pong fitting](plots/pingpong_fitting.png)

**Alpha:** 93.25 us  
**Beta:** 2.493977 ns/byte  
**Fitting method:** Let n_i be bytes and r_i the minimum RTT in microseconds. Following `fit_pingpong.py`, fix c to the smallest probe's minimum RTT (186.5 us), then fit m = sum[n_i(r_i-c)] / sum[n_i²]. Thus RTT(n) = c + mn = 186.5 + 0.004987954 n us, with alpha = c/2 and beta = 1000m/2.

These are effective Python/TCP application costs, including software and scheduling overhead, rather than bare network latency. The fitted beta corresponds to about 401 MB/s (3.21 Gbit/s), consistent with the roughly 3.1 Gbit/s large-message throughput in the CSV. The fit follows the large-message trend; a single slope does not explain every size (the 1 MiB minimum RTT is 3.246 ms versus a prediction of 5.417 ms). Both collective overlays use these same measured parameters.

---

## Part 3: Broadcast Analysis (2 points)

### 3.1 Benchmark Data (0.5 pt)

The included files `raw_data/benchmark_N4_2026-12-06T110529Z.csv` and `raw_data/benchmark_N8_2026-12-06T110654Z.csv` each contain 44 rows: four algorithms at 11 sizes (64 B, 256 B, 1 KiB, 4 KiB, 16 KiB, 64 KiB, 256 KiB, 1 MiB, 4 MiB, 16 MiB, 64 MiB). Both naive and tree broadcast are included.

The unchanged benchmark uses three warmups, 20 rounds through 256 KiB and five rounds above it. Each round records the maximum local elapsed time across ranks; the plotted value is the minimum of those maxima. Barriers and timing collection are outside the timed calls. Each CSV preserves the run UUID, timestamp and instance metadata.

### 3.2 Plot and Discussion (1.0 pt)

![Broadcast comparison N=4](plots/broadcast_comparison_N4.png)

![Broadcast comparison N=8](plots/broadcast_comparison_N8.png)

**Discussion:** Tree does not always beat naive: at every sampled size through 64 KiB, naive is faster for both node counts. Tree becomes faster at 256 KiB and remains faster at all larger sampled sizes. Across those five sizes, tree/naive ranges from 0.547 to 0.858 for N=4 (1.17–1.83× speedup), and 0.416 to 0.609 for N=8 (1.64–2.40×). At 64 MiB, naive/tree times are 569.189/462.194 ms for N=4 and 1298.941/692.266 ms for N=8.

For L = ceil(log2 N), the model predicts T_naive = (N-1)(alpha+n beta) and T_tree = L(alpha+n beta), hence ratios 2/3 and 3/7. The measured ratios at 256 KiB are 0.699 and 0.468, reasonably close; at 64 MiB they are 0.812 and 0.533. Small messages differ sharply: the 64 B ratios are 6.034 and 6.078. Socket buffering allows root's small sequential sends to complete quickly, while tree forwarding introduces intermediate receive/send dependencies. Also, the maximum of local call durations is not a globally synchronized start-to-last-completion interval: barrier-release skew and already-arrived bytes can shorten local receive durations. These timing semantics help explain why small naive timings can fall below the ping-pong-based model.

### 3.3 Anomaly Hunt (0.5 pt)

The example below is tree broadcast at N=8. Deviation = 100(measured/predicted - 1).

| Message size | Measured time | Predicted time | Deviation (%) |
| ------------ | ------------- | -------------- | ------------- |
| 64 MiB | 692.266 ms | 502.384 ms | +37.80 |

**Hypothesis:** A 64 MiB message exceeds the largest ping-pong probe (16 MiB), so the constant-beta model extrapolates beyond its fit range. Large-buffer allocation/copying, socket backpressure, and competing forwarding traffic can increase the effective transfer cost. The rise also occurs for N=4 tree broadcast (+38.00%), making a size-dependent cost plausible. These are hypotheses; no packet trace or CPU profile was collected to isolate a cause.

---

## Part 4: Allreduce Analysis (3 points)

### 4.1 Benchmark Data (0.5 pt)

The same two benchmark CSVs contain tree and ring allreduce at N=4 and N=8 for all 11 sizes, 64 B–64 MiB. They use the timing and round-selection method described in Section 3.1. Inputs are float64 arrays; n denotes total array bytes, not elements.

### 4.2 Plot with Theory Overlay (1.5 pt)

![Allreduce theory overlay N=4](plots/allreduce_theory_N4.png)

![Allreduce theory overlay N=8](plots/allreduce_theory_N8.png)

**Discussion:** Dropping gamma as permitted by the assignment, T_tree = 2L(alpha+n beta), while T_ring = 2(N-1)(alpha+n beta/N). Equating them gives n* = [(N-1)-L] alpha / {[L-(N-1)/N] beta}. With the fitted parameters, n* is 29,912 B (29.21 KiB) for N=4 and 70,381 B (68.73 KiB) for N=8.

In both measured runs, tree is faster through 256 KiB and ring is faster from 1 MiB onward. Thus the sampled crossover is bracketed by 256 KiB and 1 MiB, later than the model predicts; the exact crossing was not measured. At 256 KiB, tree/ring times are 1.486/2.631 ms (N=4) and 2.959/5.786 ms (N=8). At 1 MiB they are 5.853/4.439 ms and 10.642/8.418 ms. The extra per-step overhead of `sendrecv`, which creates and joins a receive thread, is a plausible contributor to ring's later crossover.

Tree sends the full n bytes along each critical-path stage; ring exchanges n/N bytes in each of 2(N-1) stages. For large n, the predicted ring/tree ratio tends to (N-1)/(NL): 0.375 for N=4 and 0.292 for N=8. At 64 MiB, measured ring/tree times are 316.981/1126.002 ms and 327.339/1666.737 ms, giving ratios 0.282 and 0.196 (3.55× and 5.09× speedups). The bandwidth-volume advantage agrees qualitatively with the model, while the numeric ratios reflect additional costs absent from the model, particularly for full-buffer tree transfers.

### 4.3 Anomaly Hunt (1.0 pt)

Both examples use N=8 and the same signed deviation definition as Section 3.3.

| Message size | Algorithm | Measured time | Predicted time | Deviation (%) |
| ------------ | --------- | ------------- | -------------- | ------------- |
| 64 B | Ring allreduce | 4.584834 ms | 1.305779 ms | +251.12 |
| 64 MiB | Tree allreduce | 1666.737 ms | 1004.767 ms | +65.88 |

**Hypothesis:** The 64 B ring performs 14 `sendrecv` steps. Thread creation/join, framing, array copies, and Python scheduling add fixed overhead not represented by alpha fitted from a simple two-node ping-pong. This is consistent with the elevated small-message plateau and delayed crossover. For 64 MiB tree allreduce, repeated full-buffer transfers, copies and reductions can add memory and computation costs beyond the simplified network-only prediction. Neither explanation has been isolated experimentally; the overlay quantifies where the simple model stops being accurate.

---

## Part 5: Bonus — Distributed SGD (4 points, optional)

Bonus not attempted.

### 5.1 Training Results (2 pt)

Not applicable; no training experiment was run.

### 5.2 Communication Breakdown (1 pt)

Not applicable.

### 5.3 Scaling Analysis (1 pt)

Not applicable.
