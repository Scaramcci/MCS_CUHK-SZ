# Part II 独立交付审查

Reviewer / executor: `/root/review_p2`；2026-12-05。本会话未参与实现、报告创作或 Verifier 工作。本轮是报告结构预审，不是最终交付验收。受检文件 SHA-256 见 `results/review/pre-review-version.json`。

已读根规则、根/课程/作业 README、Reviewer 角色、`src/AGENTS.md`、计划及完整六页教师手册；查看手册 pp.2、4、5、6 的渲染。目标路径无课程级、assignments 级或作业根级 AGENTS，无 `requirements/`，教师 PDF 保存在作业根目录。使用 anti-defensive-writing 和 PDF skill；只写本记录与 `results/review/`。

## Critical issues

当前四份报告源片段内未发现编造、凭据或与已读证据冲突的事实。完整 PDF、分析输出、最终 ZIP 尚未交付，未对这些产物作通过结论。

## Major issues / 尚待完成

这是已知的进行中阶段，不是要求重做训练：

- Q2–Q4 的结果表及讨论输入文件尚未生成，当前 `report.tex` 不能作为可编译终稿。完整评测、配对分析和独立验证到齐后再检查指标与解释。
- 手册 p.6 要求困难说明和每位成员贡献。最终 `closing.tex` 应含困难简述及明确的成员/贡献空白栏。用户指示暂时留空，因此保留空白、不猜身份；此版本应标为待补填候选，不能声称满足全部提交要求。
- 最终需审实际 PDF 页数/版面，以及实际 `part2-analysis.zip`，不能以源文件预审替代。

## Minor issues / 精确性建议

- `evaluation.tex` 可补一句 IFEval 使用 strict prompt-level grading：每条回答须满足该 prompt 的全部约束。当前 pass@k 公式正确，但尚未说明成功标签的严格口径（手册 p.4）。
- `protocol.tex` 的 top-128 forward-KL 描述正确；若篇幅允许，可明确教师与学生都在教师 top-128 支持集上归一化（手册 p.2）。
- `report.tex` 强制第二页放 Q3/Q4、困难说明及贡献栏。尚未编译；填实测案例后需检查内容是否溢至第三页，不能仅凭 `\newpage` 断言两页。

## Submission checklist

| 要求与来源 | 当前证据 | 状态 |
|---|---|---|
| Q1：训练题 ID、分歧、OPD 前缀来源（p.5） | `training.tex` 与实际 panel/rollout 逐项对照；教师 360 tokens、学生 395 tokens、rollout 1 正常结束、共同答案 0，分歧描述符合原文 | 当前片段通过 |
| 默认训练方法（pp.2–4） | `protocol.tex` 与训练配置/独立验证记录相符 | 当前片段通过 |
| Q2：四模型、两基准、pass@1/2/4；两 adapter 的 MATH 增益/差距及谁更近（p.5） | 表头已预留，完整结果未交付 | 待查 |
| Q3：五等级全部指标与趋势；总共 1–2 数学题，三模型同 draw，ID/level/draw/具体差异（p.5） | 表头与段落位置已预留 | 待查 |
| Q4：两 adapter 四类转移、MATH–IFEval 权衡；一个同 draw 的具体约束、prompt ID、instruction ID/pass（p.5） | 表头与段落位置已预留 | 待查 |
| 分析代码与训练备份验证 | 已读独立 Verifier 对两 TODO、训练备份及 SFT MATH 的通过记录；已知 teacher 百分数题四条标签差异须保持透明 | 增量证据已读，完整结果待查 |
| 正文 ≤2 页、附录/参考文献另 ≤2 页（p.6） | 当前只有源文件，无成稿 PDF | 未检查 |
| 困难及成员贡献（p.6） | 困难说明待写；贡献按用户指示留空 | 待补填候选 |
| ZIP 顶层 report.pdf/analysis.json/代码，booking-run 完整输出，无权重；adapter 单独本地备份（p.6） | 实际候选 ZIP 未交付 | 未检查 |

## Final readiness

**Not ready（预审阶段）**。现有 Q1 和方法片段没有实质事实错误；完成其余结果与讨论后，需交付确切 PDF/ZIP 和完整独立验证结论。下一轮由本 Reviewer 检查实际候选，不修改被审文件；成员贡献空白按用户要求保留并明确列为待补填。

## 完整候选审查：2026-12-05

同一独立 Reviewer `/root/review_p2` 审查实际 `local_artifacts/candidate/part2-analysis.zip`，SHA-256 `788cb9819a1f2ede69b94a5841e4b2c1d7aab33b827815d25e85ea8a3f37a376`；包内 PDF SHA-256 `3deadfe67452c67f4f62c00b4a99278fa8f106247853fcf9d478038b696c3de4`。本节是该确切版本的结论，替代上方进行中预审状态。

### Critical / Major issues

技术内容与打包范围无未解决 Critical/Major。成员姓名与贡献栏仍为空，这是用户明确要求的保留项；由于手册 p.6 要求各成员真实贡献，本版本是**技术内容通过、待补填候选**，不是可声称全部要求完成的 Ready。不得代填或猜测成员贡献。

### 实际包检查

- 26 个成员无重复、无路径穿越，CRC 全部通过；与官方导出相比恰好新增 `report.pdf`、`analysis.json`、`build_report_tables.py`，原有 23 成员逐字节不变。不含模型/adapter、缓存、内部角色记录或凭据文件。
- 包内 PDF 与 `report/report.pdf`、分析与 `results/run-20261205/analysis.json`、表格脚本与 `src/build_report_tables.py` 均逐字节相同。详细成员清单/大小/SHA 在 `results/review/final-candidate/review.json`。
- 解包到 Reviewer 专用目录后，实际执行包内 `python3 -B check_analysis.py`、`python3 -B analyze_results.py booking-run/scores`、`python3 -B build_report_tables.py --out <review-tables>`，均退出 0；重算分析与包内 JSON 完全相同，四个表格/恢复统计文件与正文输入逐字节相同。`pdfinfo` 确认 2 页。
- 从实际包内 PDF 重新渲染两页并目视检查：表格/公式/长题号可读，页码正确，无内容重叠、裁切或溢页。渲染与四条命令日志保存在 `results/review/final-candidate/`。

### 四问及证据核对

| 要求 | 本轮结果 |
|---|---|
| Q1 训练题、分歧、前缀来源 | 保留实际 rollout 1 的完整 ID；与 panel/rollout 一致。top-128 两分布归一化描述已补齐。 |
| Q2 四臂两基准全部 pass@1/2/4、两 adapter gain/gap、谁更近 | 数值与 summary/独立验证一致；SFT/OPD MATH gains 2.20/4.40 pp，teacher gaps 13.85/11.65 pp，OPD 更近。4 条 teacher 参考标签差异及 +0.20 pp 重评分影响透明注明。 |
| Q3 五等级全部指标、趋势及 1–2 同 draw 案例 | 五等级 N/四臂 pass@1/wins/ties 齐全，差距非单调结论成立。两道题总数符合要求；ID/level/draw 0 明确，三模型回答与报告描述一致。 |
| Q4 转移/权衡/具体约束 | SFT (407,13,11,110)、OPD (400,20,16,105) 正确。prompt 3445 draw 0 原文及三个 instruction_pass 逐条核对；两 adapter 四次均失败、原始 draw 0 通过，确属 lost。IFEval pass@1 变化 -1.66/-1.57 pp 与实际值一致。 |
| 困难说明与来源 | pinned environments 和默认 rollout cap 的简述符合实际记录；方法比较未作单机制因果归因。教师手册/代码 commit 有注明。 |
| 独立技术验证 | 已读 Verifier 完整记录：62 输出哈希、8 文件 16,656 行协议/汇总、全部 8,328 条新响应评分重放、独立 analysis 和官方导出均通过；已知 4 条 provided teacher 差异独立列明。Reviewer 没有冒称重训或重新生成模型响应。 |

### Minor issue

数学实例首句可将 `smallest multiple of 30` 精确为 `smallest positive multiple of 30`，与原题的 least positive 限定一致；不影响该题实际结果和三模型比较。若修改 PDF/ZIP，须对新哈希复审后才能沿用结论。

### Final readiness

**技术内容与当前候选包审查通过；Not ready for final submission（按用户要求暂缺真实成员/贡献）。** 已完成所有实验与报告技术内容检查，没有上传 Blackboard 或批准外部提交。下一步由用户提供成员/贡献后更新报告并重新核对实际包；如用户继续保留空白，则仅交付明确标注的待补填候选。

## 最终措辞修订复审（v2）：2026-12-05

作者采纳 `smallest positive multiple of 30` 的措辞修订。当前 ZIP SHA-256 为 `1781d9189f9ad66b34ce6b3f3e37fe57c742e015484ccd6114c0d5cfba11f08e`，内含 PDF SHA-256 为 `70a78b082acbdc130c6edcd0dcc55c7a55f5241c1a9826081460c794235838ac`。旧候选保存于 `local_artifacts/candidate/history/v1/`。

Reviewer 重新核对当前实际 ZIP：CRC 通过，26 个成员集合不变，除 `report.pdf` 外其余 25 项逐字节未变。包内 PDF 等于报告工作目录 PDF；提取文本除新增 `positive` 外完全一致（忽略版式换行/空白）。页数仍为 2；从新包 PDF 重新渲染、查看两页，无溢出/重叠/裁切。复审证据为 `results/review/final-candidate-v2/`。

上述 Minor issue 已解决；代码、分析、数据和表格未变，前轮技术核验继续适用。**当前 v2 技术内容及实际候选包通过，成员/贡献仍按用户要求留空，维持“待补填候选”，不标为最终 Ready。** 此结论替代 v1 的版本标识，未上传或提交。
