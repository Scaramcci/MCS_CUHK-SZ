# Part III 独立技术验证

Verifier /root/verify，2026-12-18，按手册 pp. 3–7 核对。项目没有单列 requirements。下列 SHA-256 对应老师导出包、修改后 exercises.py 与 analysis.json。

- local_artifacts/eval/part3-analysis.zip  3d1197e6697e2b9ba4d7b598db7ee147ad191f05c8377a008de3731a437876b7
- exercises.py  8c0129389579c92686f7a6190b1062a87d2746ec701114a5407edd7a3f212caf
- analysis.json  79a435dfca26e8bc269ce624169ec0b931db154e260588ac56b3d6c7d6da5ad0

在 local_artifacts/work 内运行以下命令，均退出 0。

```
cmp exercises.py ../../src/exercises.py
python3 -B check_analysis.py
python3 -B analyze.py run | cmp - analysis.json
python3 -B ../../results/verification/dec18/check.py > ../../results/verification/dec18/check.txt
```

**通过**　官方两项检查及输出复现。额外覆盖全部 16 种奖励和 81 种次数配对。按 prompt 哈希核验 128 题各四条，逐步核对分类及比例。核对三组各 4720 条记录的配对题目、答案、seed 及解码设置，枚举抽样子集独立核对两个基准各六个 pass 指标、覆盖转移及 ID，复算提供的五次采样分数均值及样本标准差。各组 token 与批次时间见检查输出。

**失败**　以上分析未发现差异。

**限制与交接**　未重训、重新生成或逐条重判数学答案。沿用原始正确性标签。补测用于同硬件计时，保留手册指定原始组作配对分析。提交前需对训练日志副本中的用户路径及网络标识脱敏，原始包不动。检查脚本比对导出包时排除训练日志及填写后的 exercises.py。最终报告、日志脱敏和实际 ZIP 仍需 Reviewer 核验。
