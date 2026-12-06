# Part II 独立技术验证

## 分析代码检查：2026-12-05

Verifier / executor：独立子会话 `/root/verify_p2`，未参与受检实现。任务目录为本 Part II；本轮只写 `results/verification/analysis-code/` 与此记录。验证依据为教师手册第 4–5 页 §3.3.2–3.3.3、`src/AGENTS.md`、[执行计划](plan.md)。已查看第 4 页公式渲染，pass@1 按题求平均，IFEval pass@4 采用至少一次通过的阈值。

输入版本：课程快照 `e99c89ddb7f4f762b5f9f7243afccaf0061f95e4`；本地仓库 HEAD `208f229448b7f691d1c735e29f66f083139af001`，分支 `master`，Part II 未提交。受检 `analysis_exercises.py` SHA-256：`9b2a5e7d30dfd000c134b54dd31aa54dd5af9a458d5fb64e4b43f80686696764`。全部 22 个教师文件当前哈希见 `results/verification/analysis-code/verification.json`。

### Passed checks

- 逐字节比较 22 个教师原文件，只有 `analysis_exercises.py` 改动。AST 检查确认函数名、签名、文档字符串及函数外结构保持一致；人工阅读确认改动位于两处 TODO。教师检查器、训练/评估脚本和数据均未改。
- 重新运行原始 `check_analysis.py`，退出 0；输出 `Both analysis checks passed.`，日志为 `results/verification/analysis-code/supplied-check.txt`。
- 独立检查原始/教师/SFT/OPD 正确 draw 计数 0–4 的全部 625 种组合，在五个难度等级分别构造单题，共 3,125 个单题用例。MATH 预期值直接用手册组合数公式与有理数计算，IFEval 预期值以通过题目 ID 集合的交、差及补集计算。
- 验证四组多题集合（全组合、逆序、非均匀子集、缺少中间等级）和空输入。检查每级题数、四臂 pass@1、SFT/OPD 胜负与平局数；每个 adapter 的四种 IFEval 转移均按题计数。pass@1 绝对容差为 1e-15，计数和字典键精确比较。
- 所有用例均检查输入不被修改、一次性迭代器也可得到相同结果；缺失等级不生成虚假记录。独立脚本退出 0。

实际命令（仓库根目录）：

```bash
python3 -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/analysis-code/verify.py
```

环境：本机 Python 3.14.7，标准库，无第三方包。脚本、完整 stdout、退出码及环境记录均保存在 `results/verification/analysis-code/`。测试输入为明确标注的合成 fixtures，不是实验结果。

### Failed checks

本轮覆盖范围内没有失败项。

### Warnings

训练与完整评估尚未交付本验证者，本轮未检查真实实验结果、adapter 备份、报告或候选 ZIP，不能据此认定整个作业完成。代码函数接收的是教师配对读取器产生的合法计数；超出 0–4、重复题 ID 或非法等级不是本次函数约定要求处理的输入。

### Required fixes / 下一阶段

分析实现无待修复项。待 Implementer 交付完整输出后，独立核对 160 个训练题与 rollout、默认设置、八个评分文件覆盖和配对协议、重新汇总指标及本地 adapter 文件哈希。最终报告与实际候选包需另由未参与本轮验证的 Reviewer 审查。

## SFT 完成与备份增量检查：2026-12-05

同一独立 Verifier `/root/verify_p2` 检查 `local_artifacts/run-20261205/booking-run/sft/`、独立副本 `checkpoints/run-20261205/sft-adapter/` 及对应归档。此节补充上轮结论，不覆盖正在运行的 OPD 和评估。

### Passed checks

- 重新计算下载归档 SHA-256 为 `0d476868b50316a2880abc185b164c8c1c9040d7432214b4eec53de36be28f88`，与下载的远端清单一致；归档 37 个文件与本地解包逐字节一致，文件集合一致。独立 adapter 备份的 11 个文件逐字节等于归档中的最终 adapter，亦等于 checkpoint-64 中对应文件。
- SFT summary、checkpoint-32/64 的 trainer_state、training_args 保存值一致：160 题，64 步，seed/data_seed 42，学习率 1e-5，每设备 batch 1、梯度累计 8、warmup 6、bf16、gradient checkpointing 和 completion-only loss。64×8/160 = 3.2 epochs，与 trainer 状态一致。training_args 通过 pickle opcode 读取标量，没有反序列化执行任意对象。
- 训练面板含 160 个唯一题 ID，SHA-256 `984f5e8ab2e03c60e192089334d8cb1b43638d5e34af75a5319a1f3709e614db`，与训练摘要一致。18 项远端输入哈希均与本地教师代码/输入匹配；SFT 依赖清单的九个指定包版本均与教师 README 一致。
- LoRA 配置 r=16、alpha=32、dropout=0，作用于 q/k/v/o 投影。安全解析 safetensors 的 224 个 F32 张量，覆盖 28 层、四个投影的 A/B 矩阵，共 6,422,528 个参数；形状与 rank 一致，所有数值有限，各张量非全零。最终 adapter 与 checkpoint-32 不同，与 checkpoint-64 完全一致。
- 训练历史包含每 8 步记录，终点 step=64，有限数值且与两个 checkpoint 历史对应。最终 adapter SHA-256 `b152e67a167848be72a7435e3fdc90bb902993916b43cbbcbf1ea6cfd20166f9`；summary SHA-256 `5aebd7288bde67e8249260e1b53cb50b94fb1f53f210896fa86b33f201204eb9`。

实际命令（仓库根目录）：

```bash
python3 -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/sft-backup/verify.py
```

退出 0；脚本、stdout、逐文件哈希与结果保存在 `results/verification/sft-backup/`。该检查不写入被检备份、代码或原始结果。

### Failed checks

本轮覆盖范围内没有失败项，无需修改 SFT 产物。

### Warnings / 下一阶段

本轮通过的是训练完成记录和本地备份完整性检查，未重训或载入基座模型进行推理。基座权重有远端哈希清单 `results/setup/model-sha256.txt`，本验证者未重新下载/计算其权重哈希。完整流水线退出状态、OPD、八文件评分与报告仍待核验，不能将本节称为 Part II 全部完成。

## 完整评分检查准备与教师参考重放：2026-12-05

独立验证脚本 `results/verification/verify_scores.py` 已准备，用教师提供的 original/teacher 四个参考文件实际测试。此处结果是**提供参考分数的核验**，不是本次 SFT/OPD 评估结果。

### Passed checks

- 重新校验 85 个 assets 文件，与 `results/setup/assets-sha256.txt` 一致，记录为 `results/verification/assets-check.json`。包括固定 MATH-500、IFEval 输入、Google 评分器和 NLTK 数据。
- 四个参考文件共 8,328 行，逐条核对唯一题 ID、draw=0–3、题目完整覆盖、原 prompt、预算、种子生成公式、采样参数、难度、答案及 instruction ID。每组 MATH 500×4、IFEval 541×4；original/teacher 配对协议相同。
- 用有理数组合数公式独立重算 pass@1/2/4。教师提供的 MATH 原始学生为 71.45% / 79.3667% / 86.00%，teacher 为 87.50% / 90.60% / 92.60%；数值是存档标签的汇总，不替换任何标签。
- 在隔离纯 CPU 环境中，全量重评分 4,000 条 MATH 和 4,328 条 IFEval 响应。original-MATH 的 2,000 条、original/teacher IFEval 的 4,328 条全部与存档一致。IFEval 每一条还核对单约束布尔值。
- 全部隔离环境评分依赖版本与远端 `eval-freeze.txt` 一致，见 `results/verification/scoring-version-check.json`；包名比较按 Python 包名称规范统一连字符/下划线。本地解释器为 Python 3.14.7。没有导入 GPU 模型，MATH 评分函数通过 AST 从未修改的 evaluate.py 精确提取；IFEval 使用已校验的固定评分器及 random seed。

### Failed checks / 参考数据一致性发现

teacher-MATH 的 `test/prealgebra/1233.json`（Level 4），draw 0–3 的 `correct` 标签均未能由当前固定评分器复现。题目询问面积下降百分比，reference answer 为 `10`，教师四个答案均给出 `\\boxed{10\\%}`。存档为 `parsed="[]", correct=false, boxed=true`；本地评分得到 `parsed="[10*(1/100)]", correct=true, boxed=true`。四条差异外无其他标签差异，详细记录见 `provided-reference-replay/percent-answer-detail.json`。

参考文件 SHA-256 与教师原始快照一致，故这不是本次实现或下载改变数据。保留原始参考标签，报告主表按手册使用 provided teacher 分数；若按本地重评分，该题使 teacher 各项 pass@k 增加 0.20 个百分点。此检查以退出 1 明确记录差异，没有将其包装为全通过。主执行者正在实际远端 eval 环境复核这四条，以区分解释器差异与提供参考文件本身的评分差异。

### 证据与下一阶段

实际运行（仓库根目录）：

```bash
DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/.venv/bin/python -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/verify_scores.py --scores DDA5001_Machine_Learning/assignments/Final_proj_part2/src/data/reference --arms original teacher --out DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/provided-reference-replay
```

完整输出与退出码为 `results/verification/provided-reference-replay.stdout.txt`、`.exit`；逐文件哈希、指标和所有差异为该目录内 `verification.json`。首次依赖安装受沙箱网络限制失败，保留 `scoring-install.txt` 和退出码；授权网络后安装成功，保留 `scoring-install-network.txt` 和退出码，未覆盖失败记录。

初次 `pip freeze` 包含宿主 `PYTHONPATH` 导入的无关 ROS 包，因此改用解释器 `-I` 隔离模式重新列依赖并完整重跑上述命令（在 `-B` 前加 `-I`，输出目录改为 `provided-reference-replay-isolated`）。隔离重跑仍得到完全相同的指标和四条差异；完整记录为该新目录及同名前缀 `.stdout.txt`、`.exit`。后续正式核验使用 `-I -B`。首轮记录仍保留，没有覆盖。

SFT/OPD 文件下载后，使用同一检查器检查所有八文件，并将独立的 per-level 与 IFEval transitions 结果和正式 analysis.json 对照。未收到的新结果尚未验证。

## OPD 完成与备份增量检查：2026-12-05

独立 Verifier `/root/verify_p2` 检查已下载的 OPD 产物，检查脚本及输出位于 `results/verification/opd-backup/`。

### Passed checks

- 下载归档 SHA-256 `70485018dc3e5210976cce8f81316c17df8e0ad5d1a716552443095fbd1bcf57` 与远端清单一致；13 个归档文件与本地解包逐字节一致。独立 adapter 备份的 11 个文件与解包相同；另外重新校验 `training-output-sha256.txt` 的全部 50 个 SFT/OPD 文件。
- 160 次更新、160 个唯一训练题、每题一次学生生成 rollout；题 ID 集合与教师面板相同，seed=42、prefix_source=student，面板哈希与 SFT 一致。完整 rollout 与 summary 元数据逐条吻合，rollout_index 连续为 1–160；第 40/80/120 条提前下载快照均通过各自远端哈希校验，且逐字节等于终稿前缀。
- 153 条正常停止、7 条达到 3,072 token 上限；7 条在日志中也对应 truncated_fraction=1，保留原始截断响应。逐步生成长度与 rollout 一致，160 条逐步 loss、on_policy_loss、梯度范数等全部为有限值，训练 epoch 从 1/160 至 1。
- 安全读取 training_args 标量核对默认设置：lmbda=1、beta=0、teacher top-k=128、loss_add_tail=false、温度 1、top-p=0.8、top-k=20、prompt cap=768、completion cap=3072、batch/梯度累计均为 1、lr=1e-5、warmup=16、bf16 和梯度检查点。九个指定依赖版本与教师 README 一致。
- LoRA r=16、alpha=32、四种 attention 投影；224 个 F32 张量、6,422,528 参数，形状、有限性和非全零检查通过。OPD 权重与 SFT 不同；OPD adapter SHA-256 为 `0c81c7c071b08c362351cf3f019201a47dd51d176c0efad376e7fec04011448d`。
- OPD summary SHA-256 `b62f91a80b6462cd6f03ef742365309057e2a6aeee391f92a1be8b42fe91e194`，rollouts SHA-256 `c31a9699b490d7475d25a20aac7d22ff1631aa605887bf901b3b8face7dadc2e`；记录训练耗时 6358.540805 秒、峰值显存 21.993641 GiB。

实际命令（仓库根目录）：

```bash
python3 -I -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/opd-backup/verify.py
```

退出 0。没有修改受检输出或代码，没有使用远端 GPU。

### Failed checks / Warnings

OPD 产物与备份在本轮覆盖内无失败项。此检查证明保存配置、完成记录与备份一致，不是训练重放；正式评估尚未交付，整体作业验收仍待完成。

### 提供参考数据差异的远端复核

已读取主执行者下载的 `results/setup/reference-percent-recheck.json`：实际远端 eval 环境也将该四条 teacher 百分号答案重算为 true，与本地隔离评分一致。因此该差异不能归因于本地 Python 3.14 与远端 Python 3.12 的区别。继续保留提供参考标签和主表 87.50% 的 teacher MATH pass@1；报告可用短注说明该参考数据一致性发现，不影响当前训练完成结论。

## SFT MATH 评估增量检查：2026-12-05

独立 Verifier `/root/verify_p2` 检查新下载的 `booking-run/scores/sft-math.jsonl`。SHA-256 为 `43de1ee9349e684512bfd0db69b189f9a1cb673737adeb8b4b88977a4e8ad21e`，与主执行者提供的远端哈希一致。

- 500 个题 ID 各有 draw 0–3，共 2,000 行，无缺失或重复；预算、种子公式、采样参数、prompt、难度和参考答案与固定 assets 一致。
- 将每个 `(id, draw)` 的 prompt/seed/sampling/budget/level/answer 直接与 provided original、teacher 两文件配对，全部一致；记录见 `results/verification/sft-math-replay/hash-protocol.json`。
- 使用固定评分函数全量重评分 2,000 条响应，correct 和 boxed 均与原记录一致，零差异；组合数公式独立汇总为 pass@1 **73.65%**、pass@2 **81.0667%**、pass@4 **86.80%**。

实际命令（仓库根目录）：

```bash
DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/.venv/bin/python -I -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/verify_scores.py --scores DDA5001_Machine_Learning/assignments/Final_proj_part2/local_artifacts/run-20261205/booking-run/scores --arms sft --benchmarks math --out DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/sft-math-replay
```

退出 0；stdout、退出码、版本及重评分记录均在 `results/verification/` 下对应前缀文件和目录。本增量范围内无待修复项；SFT IFEval 与 OPD 两基准尚待交付，不预填整体完成结论。

## SFT IFEval 评估增量检查：2026-12-05

独立 Verifier `/root/verify_p2` 检查 `booking-run/scores/sft-ifeval.jsonl`，SHA-256 `1720f2ca0b0ac30a33d444647d05d3e08b7711afde2dc492c373ac4c411ed3bc` 与远端哈希一致。

- 541 个 prompt 各有 draw 0–3，共 2,164 行，完整无重复；预算、采样、逐题逐 draw 种子、prompt 和 instruction IDs 与 assets 及 provided original/teacher 配对一致。
- 使用固定 Google 严格评分器和同版本依赖全量重放 2,164 条响应；每条 `correct` 和完整 `instruction_pass` 均与存档一致，零差异。
- 独立有理数组合数汇总为 pass@1 **67.929760%**、pass@2 **73.321010%**、pass@4 **77.264325%**。

实际命令（仓库根目录）：

```bash
DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/.venv/bin/python -I -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/verify_scores.py --scores DDA5001_Machine_Learning/assignments/Final_proj_part2/local_artifacts/run-20261205/booking-run/scores --arms sft --benchmarks ifeval --out DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/sft-ifeval-replay
```

退出 0，证据为 `results/verification/sft-ifeval-replay/` 和同名前缀 stdout/exit。本增量范围内无待修复项；OPD 两基准及全局配对分析尚待完成。

## OPD MATH 评估增量检查：2026-12-05

独立 Verifier `/root/verify_p2` 检查 `booking-run/scores/opd-math.jsonl`，SHA-256 `aebf005965413535cb6f11f00601893d9d4ba347e7603eff8a71e37e062c643f` 与远端哈希一致；提前下载的前 512 行快照 SHA-256 `f4c8c1bde553c3f2ff372b99379cf5b470acc0591d6b44a5d8e94dc767075d3b` 通过，且等于终稿字节前缀。

- 500×4 行完整无重复，原始 prompt、种子、采样、预算、难度和答案与固定 assets 一致，并与 original/teacher/SFT 三文件逐 draw 对齐。
- 全量重评分 2,000 条响应，correct/boxed 零差异；独立 pass@1 **75.85%**、pass@2 **83.033333%**、pass@4 **87.60%**。
- 已读取报告拟用两个实例的完整响应。`test/number_theory/1032.json`（Level 3, draw 0）：original/SFT 的枚举漏掉 2220 并给出 202020；OPD 枚举到 2220，标签为正确。其响应使用候选检查，并未给出穷尽性最小值证明，报告不应把它描述成完整证明。`test/prealgebra/1622.json`（Level 2, draw 0）：original/SFT 用三角形周长 21÷3=7 得六边形周长 42；OPD 把周长 21 误作边长，算得 126。题号、难度、draw、解析答案和标签均与拟写事实相符。

实际命令（仓库根目录）：

```bash
DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/.venv/bin/python -I -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/verify_scores.py --scores DDA5001_Machine_Learning/assignments/Final_proj_part2/local_artifacts/run-20261205/booking-run/scores --arms opd --benchmarks math --out DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/opd-math-replay
```

退出 0；证据在 `results/verification/opd-math-replay/` 及同名前缀 stdout/exit。此增量无待修复项；最后一组 OPD IFEval 和全局分析仍待核验。

同轮补充：从四组 MATH 原始评分记录，以每题正确 draw 数独立分组、用 `Fraction` 计算 pass@1，与 `results/setup/math-by-level.json` 逐项完全一致。Levels 1–5 题数为 43/90/105/128/134；SFT wins 55、OPD wins 88、ties 357。OPD−SFT pass@1 的百分点差依次为 0、1.944444、3.333333、1.171875、3.171642，不是随难度单调增大。独立全表及比较结果在 `results/verification/opd-math-replay/independent-by-level.json`。

## 完整运行、配对分析与官方导出验证：2026-12-05

独立 Verifier `/root/verify_p2` 对完成版本进行整体检查。受检目录 `local_artifacts/run-20261205/booking-run/`，远端运行退出码为 0，按 timing.tsv 起止计算为 12,711 秒。最终机器导出 ZIP（尚未加入报告）SHA-256：`9c5621744d2c94958417980d908e8488b3a67e9c6ca80f26d2373a7ab0b33a0e`。

### Passed checks

- 远端 `setup/output-sha256.txt` 的 62 个输出文件全部重新计算哈希，与本地对应文件一致。训练、四个评估阶段和 report_ready 的时间标记齐全、有序，elapsed-seconds 与时间差一致；流水线日志含 `Report ready after 12711 seconds`，保存退出码为 0。
- OPD IFEval SHA-256 `da16808781a5116f81b4ad0a5ca5bf1577c369d58dfe87b199076b42d1af37c6` 与远端一致。541×4 条完整，逐条严格评分及 `instruction_pass` 全量重放零差异。独立 pass@1/2/4 为 **68.022181% / 73.413432% / 76.894640%**。
- 八个分数文件共 16,656 条，整体检查唯一题/draw、完整覆盖、逐题协议、种子、预算、采样和 benchmark 标签。所有四臂匹配，summary.csv 的全部指标与独立有理数汇总一致（浮点比较绝对容差 1e-14）。本次新训练的 SFT/OPD 共 **8,328** 条响应重评分全部一致。
- original/teacher 四参考文件和训练面板均与教师原件逐字节相同，没有因发现评分差异而修改标签。全部 16,656 条重评分仍仅有前述 teacher-MATH 四条百分号解析差异。
- 独立从原始评分记录重建 per-level 与 IFEval 转移，和远端 `analysis.json` 完全相同；再次运行官方 analyze_results.py 及 check_analysis.py 均退出 0，分析输出与独立结果相同。IFEval `(retained,lost,gained,still_failing)` 为 SFT **(407,13,11,110)**，OPD **(400,20,16,105)**；每组总数 541，原始通过数均为 420。
- 官方机器导出 ZIP 的 23 个成员无重复、无路径穿越、CRC 全部通过；文件集合精确等于原始 export_analysis.py 的 CODE/RUN_FILES 加 README，内容逐字节等于当前源码和本地输出，不含模型权重或 adapter。此检查不是包含报告的最终候选包审查。
- 在验证者输出目录运行 build_report_tables.py，以独立 analysis 和实测 summary 生成表格；汇总数字与独立验证一致。MATH 对原始学生提升为 SFT +2.20 pp、OPD +4.40 pp；距提供 teacher 为 SFT 13.85 pp、OPD 11.65 pp。

实际命令（仓库根目录）：

```bash
DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/.venv/bin/python -I -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/verify_scores.py --scores DDA5001_Machine_Learning/assignments/Final_proj_part2/local_artifacts/run-20261205/booking-run/scores --out DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/full-score-replay
python3 -I -B DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/final-run/verify.py
python3 -I -B DDA5001_Machine_Learning/assignments/Final_proj_part2/src/build_report_tables.py --run DDA5001_Machine_Learning/assignments/Final_proj_part2/local_artifacts/run-20261205/booking-run --analysis DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/full-score-replay/independent-analysis.json --out DDA5001_Machine_Learning/assignments/Final_proj_part2/results/verification/final-run/report-tables
```

### 已知差异与结论边界

全量评分重放命令保留退出 1，用于显式呈现四条**提供参考标签差异**；最终核验脚本精确比较差异清单，确认没有新增差异，退出 0，状态为 `PASS_WITH_KNOWN_REFERENCE_LABEL_DISCREPANCY`。不修改或忽略差异后宣称标签全面相同。

当前完成版本的实现、训练记录、备份、评分覆盖和分析汇总技术核验通过，带上述已说明参考数据差异。未重新训练或重新生成所有模型响应；所做的是实际产物、响应评分和分析重放。报告内容、版面、留空贡献字段及包含报告的最终候选包交由另一独立 Reviewer 审查。

证据：`results/verification/full-score-replay/`（全量评分、独立分析、哈希与版本）、`results/verification/final-run/`（62 文件与官方 ZIP 核验、官方命令重放及表格），stdout/exit 文件均与相应目录同前缀保存。
