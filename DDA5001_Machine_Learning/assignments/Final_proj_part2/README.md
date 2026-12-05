# DDA5001 Final Project · Part II

教师要求见原件 `DDA5001_P2_Project_Handbook.pdf`（尤其 pp.4–6）。作业要求默认 SFT/OPD 各训练一次，比较 original、teacher、SFT、OPD 在 MATH-500 和 IFEval 上的四次采样结果，并提交正文至多两页的报告及分析代码/结果。截止为 Dec 11 23:59；手册未注明时区。

## 当前状态

2026-12-05：两处分析函数完成，教师检查及独立代码验证通过。服务器环境和模型正在准备，正式训练和评估尚未完成。用户要求成员贡献暂时留空，最终候选将保留该空白。未上传 Blackboard，未提交或推送 Git。

## 来源与目录

- 教师代码固定版本：`e99c89ddb7f4f762b5f9f7243afccaf0061f95e4`，来源 [课程 p2](https://github.com/CUHKSZ-Course/DDA5001-26Fall/tree/e99c89ddb7f4f762b5f9f7243afccaf0061f95e4/p2)。原始快照在 `local_artifacts/upstream/`；工作副本在 `src/`。
- 训练面板和原始/教师参考分数在 `src/data/`，仅本地保存。全部源文件与输入哈希在 `results/setup/source-sha256.json`。
- [计划](notes/plan.md)、[代码调查](docs/rse/specs/research-part2.md)、[独立验证](notes/verification.md)。
- 本次远程独立工作目录 `/226040255/dda5001-p2-20261205`；硬件 RTX A6000 48 GB。Python 3.12、三套教师固定依赖，模型使用 README 中的固定 revision。
- 结果下载目标 `local_artifacts/run-20261205/`，adapter 备份目标 `checkpoints/run-20261205/`；下载后需逐文件对比远端 SHA-256，尚未获得的结果不记为完成。

## 已执行的本地检查

```bash
python3 src/check_analysis.py
python3 -B results/verification/analysis-code/verify.py
```

完整命令和退出状态见 `notes/verification.md`。第一次原代码检查在未完成 TODO 处失败；完成版通过。只修改教师允许的两个函数体，原测试和训练/评估脚本保持不变。

## 结果与备份约定

训练结束后下载日志、摘要、160 条 OPD 轨迹、8 个分数文件、summary.csv、analysis.json 和两份 adapter；权重单独保留，不放提交 ZIP。数据和生成回答保持本地；代码、报告、轻量摘要及校验记录可跟踪。报告只采用实际运行证据；成员贡献空白的版本为待补填候选。
