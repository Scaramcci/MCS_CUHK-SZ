# DDA5001 Final Project · Part II

教师要求见原件 `DDA5001_P2_Project_Handbook.pdf`（尤其 pp.4–6）。作业要求默认 SFT/OPD 各训练一次，比较 original、teacher、SFT、OPD 在 MATH-500 和 IFEval 上的四次采样结果，并提交正文至多两页的报告及分析代码/结果。截止为 Dec 11 23:59；手册未注明时区。

## 当前状态

2026-12-05：默认 SFT/OPD 训练和四项评测全部完成，原始流程退出码 0，训练至结果汇总用时 12,711 秒。全部输出和两套 adapter 已下载；62 个输出文件通过远端/本地哈希核对。独立 Verifier 对新训练两臂的全部 8,328 条回答重评分，无差异；八个分数文件的配对协议、汇总和分析均通过。两页报告与候选 ZIP 已生成，已通过独立 Reviewer 对实际包的审查与修订复审。用户要求组员及贡献暂时留空，因此此版本为待补填候选。未上传 Blackboard，未提交或推送 Git。

| 模型 | MATH pass@1 / 2 / 4 | IFEval pass@1 / 2 / 4 |
|---|---|---|
| Original（提供） | 71.45 / 79.37 / 86.00 | 69.59 / 74.61 / 77.63 |
| SFT（实测） | 73.65 / 81.07 / 86.80 | 67.93 / 73.32 / 77.26 |
| OPD（实测） | 75.85 / 83.03 / 87.60 | 68.02 / 73.41 / 76.89 |
| Teacher（提供） | 87.50 / 90.60 / 92.60 | 83.36 / 85.92 / 87.62 |

单位均为百分比。MATH pass@1 上，SFT / OPD 比 Original 高 2.20 / 4.40 个百分点，距 Teacher 为 13.85 / 11.65 个百分点。IFEval pass@4 转移计数（保留/丢失/新增/仍失败）为 SFT 407/13/11/110、OPD 400/20/16/105。提供的 Teacher MATH 中有四条百分数答案标签与当前评分器不同；按要求保留原标签，若重新评分 Teacher 各 pass@k 均增加 0.20 个百分点。报告已说明该口径。

## 交付与本地备份

- [两页报告](report/report.pdf)，源文件 [report.tex](report/report.tex)。
- [待补填候选 ZIP](local_artifacts/candidate/part2-analysis.zip)：报告、analysis.json、完成的分析代码、辅助脚本及官方 booking-run 输出；不含模型权重。SHA-256 `1781d9189f9ad66b34ce6b3f3e37fe57c742e015484ccd6114c0d5cfba11f08e`。
- [分析结果](results/run-20261205/analysis.json)、[轻量成绩摘要](results/run-20261205/benchmark-summary.json)、[下载校验](results/setup/final-download-check.json)。
- 完整运行输出：`local_artifacts/run-20261205/booking-run/`；完整日志：`local_artifacts/run-20261205/setup/pipeline.txt`；官方原始导出：`local_artifacts/run-20261205/part2-analysis.zip`；下载原包均保留。
- 单独 adapter：`checkpoints/run-20261205/sft-adapter/`、`checkpoints/run-20261205/opd-adapter/`，训练目录中也保留对应原件。两套均已独立核验。
- Part I 原有本地结果及 12 份权重已确认存在，权重按其清单复核通过；记录在 [Part I 备份检查](results/setup/part1-backup-check.json)，未修改 Part I。

组员和真实贡献在 `report/closing.tex` 补填。修改 PDF 后需重新打包和复审；候选不是已提交作业。

## 来源与目录

- 教师代码固定版本：`e99c89ddb7f4f762b5f9f7243afccaf0061f95e4`，来源 [课程 p2](https://github.com/CUHKSZ-Course/DDA5001-26Fall/tree/e99c89ddb7f4f762b5f9f7243afccaf0061f95e4/p2)。原始快照在 `local_artifacts/upstream/`；工作副本在 `src/`。
- 训练面板和原始/教师参考分数在 `src/data/`，仅本地保存。全部源文件与输入哈希在 `results/setup/source-sha256.json`。
- [计划](notes/plan.md)、[代码调查](docs/rse/specs/research-part2.md)、[独立验证](notes/verification.md)、[独立审查](notes/review.md)、[报告证据](notes/report-evidence.md)。
- 本次远程独立工作目录 `<remote-workspace>/dda5001-p2-20261205`；硬件 RTX A6000 48 GB。Python 3.12、三套教师固定依赖，模型使用 README 中的固定 revision。
- 数据、模型和原始回答只在本地/本次授权服务器保存，不进入 Git。轻量分析、代码、报告和校验记录可跟踪；本地保存不等于已有异地备份。

## 已执行的本地检查

```bash
python3 src/check_analysis.py
python3 -B results/verification/analysis-code/verify.py
```

完整命令和退出状态见 `notes/verification.md`。第一次原代码检查在未完成 TODO 处失败；完成版通过。只修改教师允许的两个函数体，原测试和训练/评估脚本保持不变。

## 本地复算与报告生成

在本作业目录运行（分析仅需 Python 标准库；报告编译需 LaTeX）：

```bash
python3 src/check_analysis.py
python3 src/analyze_results.py local_artifacts/run-20261205/booking-run/scores > analysis.recomputed.json
python3 src/build_report_tables.py --run local_artifacts/run-20261205/booking-run --analysis results/run-20261205/analysis.json --out report/tables
python3 src/inspect_trajectory.py ifeval 3445 --draw 0 --run local_artifacts/run-20261205/booking-run
cd report
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=../local_artifacts/report-build report.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=../local_artifacts/report-build report.tex
```

检查生成 PDF 后，将其复制到 `report/report.pdf`，从作业目录运行 `python3 notes/package.py <新的候选ZIP路径>`。脚本拒绝覆盖旧候选。实际远程安装/启动脚本与环境记录保存在 `local_artifacts/run-20261205/setup/`，可跟踪的依赖冻结与模型/输入哈希在 `results/setup/`。训练按固定 revision、seed 42 和教师默认参数执行；未另做全流程重新训练复现。
