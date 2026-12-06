# Four-minute poster pitch

Timing is a rehearsal guide, not a measured delivery time. The main script is approximately 558 words; rehearse aloud and adjust pace. Member introductions are intentionally omitted until identities are supplied.

## 0:00–0:40 — Question

Our question is: where should a fixed LoRA parameter budget go?

A uniform rank is easy to choose, but it does not tell us whether attention, the MLP, or later layers deserve more capacity. We tested these preferences on Qwen2.5-1.5B sentiment classification. We also compared ordinary LoRA with quantized LoRA and a sequential bottleneck adapter.

The main finding is that late-layer allocation gives a small, consistent gain in our two seeds, while changing the adaptation family produces the larger memory and time choices.

## 0:40–1:30 — Fair comparison

Please look at the allocation table on the left.

All four LoRA allocations have exactly 9,232,384 trainable parameters. We count each projection's dimensions, so equal rank sums are not mistaken for equal parameter budgets. The late-layer version uses rank four in the first eighteen layers and ranks fifteen or sixteen in the last ten.

Every configuration trains on the same five thousand examples for two epochs. The effective batch is sixteen, and each run performs 626 updates. We use two seeds and the same data order within each seed. The final checkpoint is always used. The held-out evaluation contains 872 examples.

The bottleneck adapter is approximately matched: its integer width gives 0.188 percent more parameters. We disclose that difference.

## 1:30–2:35 — Results and resource choices

The results table and seed plot show all twelve runs.

Late-layer LoRA has the highest mean accuracy, 95.47 percent, compared with 95.18 percent for uniform LoRA. This corresponds to two additional correct examples in one seed and three in the other. Attention-heavy allocation ties the uniform mean, while MLP-heavy allocation averages 94.95 percent. The error bars show sample standard deviations from two seeds, not confidence intervals.

For resources, the adapter reaches 95.36 percent and uses about 8.5 minutes of measured training time per run, compared with 13.9 minutes for uniform LoRA. That is 39.2 percent less observed time.

QLoRA reaches 94.72 percent and reduces peak allocated memory from 4.86 to 4.01 GiB, a 17.5 percent reduction. Its training time is longer, about 17.6 minutes. So the choice depends on whether memory or time is the tighter constraint. These timings come from one shared RTX A6000 and are not universal speed guarantees.

## 2:35–3:25 — Failure and format diagnostic

The failure example at the bottom is useful because all six methods make the same mistake in seed forty-two. The review expresses liking for the characters but qualifies that feeling as pity. Its gold label is positive; every model predicts negative. More capacity in a different location does not resolve every compositional judgment.

We also found an evaluation trap. The unadapted base often generates a correct-looking label followed by extra text, which our fixed strict parser rejects. A post-hoc first-label diagnostic gives 93.12 percent for the BF16 base and 88.53 percent for raw NF4. We keep the original strict metric and report this diagnostic separately, rather than interpreting format failures as pure sentiment failures.

## 3:25–4:00 — Scope and takeaway

The study covers one model, one task and two seeds. Independent checks recomputed every score, and three representative checkpoints reproduced all predictions in a clean environment.

Our takeaway is precise: late-layer allocation is the best mean-accuracy choice in this experiment, with a small paired gain. The adapter offers a favorable observed time trade-off, while QLoRA offers a memory trade-off. Exact budget accounting and explicit output-format checks are essential to interpreting those comparisons.

# Ninety-second version

We ask where a fixed LoRA budget should go: uniformly across the model, toward attention, toward the MLP, or toward later layers.

We keep exactly 9.23 million trainable parameters across the LoRA variants and train Qwen2.5-1.5B on the same five thousand SST-2 examples. Six configurations and two seeds give twelve runs, evaluated on 872 held-out examples.

Late-layer LoRA reaches the highest mean accuracy, 95.47 percent, versus 95.18 percent for uniform LoRA. The paired gain is two and three examples. Attention-heavy allocation ties the uniform mean, and MLP-heavy allocation averages 94.95 percent.

Changing adaptation family gives clearer resource choices. A bottleneck adapter reaches 95.36 percent with 39.2 percent less observed training time. QLoRA reduces memory by 17.5 percent and reaches 94.72 percent, but takes longer to train.

Two seeds and a single task do not establish a universal ranking. We also separate output-format errors from sentiment errors in the unadapted controls. The practical message is to count parameters exactly and compare accuracy, memory and time together under one frozen protocol.

# Optional one-minute extension for a five-minute discussion

The fixed-budget construction uses the actual attention and MLP projection dimensions. One shared rank costs 9,728 parameters per layer in attention and 31,488 in the MLP. This means that adding one rank to attention and removing one from the MLP would change the total budget. We instead solve the integer accounting constraint and distribute remainders deterministically across layers.

We also keep both directions of a disagreement. In the first attention-gain example, attention-heavy LoRA correctly labels a descriptive documentary review. In the first reverse example, it incorrectly treats a criticism of a friendship story as positive. Those cases illustrate why one selected success cannot establish an aggregate advantage: attention-heavy and uniform LoRA have exactly the same two-seed mean here.

# Recorded replay and likely questions

Run from the project directory after generating or restoring the local raw predictions:

```bash
python src/replay_prediction.py --method L-U --seed 42 --id 0
python src/replay_prediction.py --method L-U --seed 42 --id 13
python src/replay_prediction.py --method L-A --seed 42 --id 266
python src/replay_prediction.py --method L-A --seed 42 --id 292
```

These commands replay saved predictions; they do not perform live inference.

- **Why two seeds?** They satisfy the planned bounded experiment and expose variation. We do not claim statistical significance or universal optimality.
- **Why are unadapted strict scores so low?** Continued text is rejected by the prespecified parser. The separate first-label diagnostic measures the size of that format effect without replacing the primary result.
- **Are all budgets exact?** The five LoRA/QLoRA configurations match exactly. The adapter's integer bottleneck width is 0.188 percent above the target.
- **Is the adapter always faster?** This implementation was faster in the measured runs. Shared GPU load, architecture and hardware affect timing.
- **What was independently reproduced?** All metrics were recomputed, and all saved predictions for three representative seed-42 checkpoints were reproduced in a clean environment. A full independent retraining was not performed.
- **What did AI do?** Codex assisted planning, coding, execution, analysis and drafting. Human contributions must be supplied by the actual members.
