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
