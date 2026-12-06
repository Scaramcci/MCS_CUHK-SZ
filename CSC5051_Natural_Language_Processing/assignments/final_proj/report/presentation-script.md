# Four-minute poster pitch

The timing below is a rehearsal guide, not a measured delivery. Rehearse aloud before presenting. Member introductions remain blank until supplied.

## 0:00–0:40 — Question

Where should a fixed LoRA parameter budget go?

A uniform rank is convenient, but attention projections, MLP projections and later layers may use capacity differently. We compared four allocations on Qwen2.5-1.5B sentiment classification. We also compared uniform LoRA with QLoRA and a sequential bottleneck adapter.

Our main finding is that allocation differences are small and depend on the seed. Adaptation families produce clearer choices in memory and observed training time.

## 0:40–1:30 — Fair comparison

All four LoRA allocations have exactly 9,232,384 trainable parameters. We count the actual projection dimensions; equal sums of ranks would not guarantee equal budgets. The late-layer allocation gives extra capacity to the final ten of twenty-eight layers.

Each method uses the same five thousand training examples, two epochs and 626 updates. The evaluation contains 872 held-out examples. Within each seed, data order is identical across methods. We always evaluate the final checkpoint, without choosing it from development scores.

The original comparison used two seeds. After reviewing those results, we fixed a third seed and added six runs, keeping every other training setting unchanged. The final comparison contains eighteen runs. This extension checks stability; it is not a new blind test.

## 1:30–2:35 — Results and resources

The late-layer mean is 95.26 percent, compared with 95.18 percent for uniform LoRA. The paired differences are two extra correct examples, three extra examples, and three fewer examples. The third seed therefore changes the apparent consistency of the original advantage.

The four LoRA means span only 0.27 percentage points. We report all seed scores and sample standard deviations, without claiming a stable winner or statistical significance.

The bottleneck adapter matches uniform LoRA's mean accuracy, 95.18 percent, with about 8.32 minutes of measured update time versus 13.82 minutes. That is 39.8 percent less observed time.

QLoRA reaches 94.57 percent and reduces peak allocated memory from 4.86 to 4.01 GiB, a 17.5 percent reduction. It takes about 17.62 minutes per run. These measurements describe this implementation on a shared A6000. The report also separates the original and added batches so date-specific timing variation remains visible.

## 2:35–3:25 — Failure and format

Our fixed failure example is a positive review that mixes liking the characters with feeling pity. All six methods misclassify it in seed forty-two. Moving capacity does not resolve every difficult sentiment judgment.

There is also a formatting issue in the unadapted controls. They often produce a label followed by extra text, which the prespecified strict parser rejects. A separately labelled post-hoc first-label check gives 93.12 percent for the BF16 base and 88.53 percent for raw NF4. We retain the strict primary metric and do not equate those format failures with pure sentiment failures.

## 3:25–4:00 — Takeaway

This study covers one model, one task and three seeds. The third seed was valuable because it tested whether the initial pattern persisted.

Our practical takeaway is to compare accuracy, memory and time under an exactly accounted budget. In this experiment, allocation rankings vary across seeds, while adapters offer lower observed update time and QLoRA offers lower memory use. Reproducibility records and prediction replay make both the small differences and the resource choices auditable.

# Ninety-second version

We compare four ways to allocate a fixed LoRA budget: uniform, attention-heavy, MLP-heavy and late-layer-heavy. All have exactly 9.23 million trainable parameters. We also include QLoRA and a bottleneck adapter, using the same model, five thousand training examples and evaluation protocol.

Eighteen runs across three seeds show closely spaced allocation results. Late-layer LoRA averages 95.26 percent against 95.18 percent for uniform LoRA, but the paired changes are plus two, plus three and minus three correct examples. The third seed was added after reviewing the initial experiment and shows why the original advantage should not be described as consistent.

The adapter matches uniform LoRA's mean with 39.8 percent less observed update time. QLoRA uses 17.5 percent less peak allocated memory at 94.57 percent accuracy. Timings depend on our shared GPU execution.

We preserve a common failure case and separate base-model output-format problems from sentiment judgments. The message is to report seed variation and resource trade-offs together, rather than choosing a winner from one favorable run.

# Optional one-minute extension

The exact budget depends on matrix dimensions. One shared rank costs 9,728 parameters per layer in attention and 31,488 in the MLP. We solve the integer accounting constraint and distribute remainder ranks deterministically. Simply adding one attention rank and removing one MLP rank would not preserve the budget.

We also keep both directions of an allocation disagreement at seed forty-two. Attention-heavy LoRA correctly labels a descriptive documentary review that uniform LoRA misses, but incorrectly labels a criticism of a friendship story that uniform LoRA gets right. Those examples explain individual disagreements; the complete three-seed table determines the aggregate comparison.

# Recorded replay and questions

Run from the project directory after generating or restoring the raw predictions. The commands use the current summary's run mapping:

```bash
python src/replay_prediction.py --method L-U --seed 42 --id 0
python src/replay_prediction.py --method L-U --seed 42 --id 13
python src/replay_prediction.py --method L-A --seed 42 --id 266
python src/replay_prediction.py --method L-A --seed 42 --id 292
```

These are recorded predictions, not live inference.

- **Why add a third seed?** To check stability after observing small initial differences. It was fixed before the added runs, with no other training changes.
- **Does late-layer LoRA win?** It has the highest mean here, but the paired difference changes sign. We do not claim a stable ranking.
- **Are budgets exact?** LoRA/QLoRA match exactly. Adapter width produces 0.188 percent more trainable parameters.
- **Is the adapter always faster?** No universal speed claim is made; these are synchronized update times from this implementation and hardware.
- **What did AI do?** Codex assisted planning, coding, execution, analysis and drafting. Actual member contributions remain for the team to fill.
