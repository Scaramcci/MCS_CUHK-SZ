# Part II 执行计划

2026-12-05；Planner / executor: Codex 主会话 `/root`。用户授权完成作业、在指定服务器运行并下载结果；成员贡献按用户指示留空。当前 Git 为 `master`，起点 `208f229448b7f691d1c735e29f66f083139af001`，Part II 原始目录未跟踪。无课程级、assignments 级或 Part II 级附加 AGENTS；教师代码的 `src/AGENTS.md` 适用。

## 要求与验收

| 要求 | 教师手册来源 | 产物及验收 |
|---|---|---|
| 默认设置各训练 SFT/OPD 一次 | p.3–4 §3.3.1 | 原始 run.sh；64/160 步，160 个共同训练题，seed 42 |
| MATH-500 / IFEval 四次采样 | p.4 §3.3.2 | 8 个分数文件，每组分别 2000/2164 行；原教师汇总器核对协议 |
| 完成两处分析 | p.4–5 §3.3.3 | analysis_exercises.py；原始 check_analysis.py 前失败后通过 |
| 四个报告问题 | p.5 §3.3.3 | 训练轨迹；两基准 pass@1/2/4 与教师差距；五难度表及 1–2 同 draw 数学实例；IFEval 转移及一个具体约束 |
| 报告、代码和输出 ZIP | p.6 §3.4 | 正文至多 2 页，参考文献与附录合计至多另 2 页；part2-analysis.zip 顶层 report.pdf/analysis.json/代码 |
| adapter 本地备份 | p.6 §3.4 | checkpoints/ 下分别备份 SFT/OPD；逐文件 SHA-256 对比；ZIP 不含权重 |

截止：Dec 11 23:59（手册 p.1；时区未写明）。教师 PDF 原件保留顶层；原目录无 README 和 requirements/。完整手册已提取，公式与任务/提交页已渲染查看。

## 执行顺序

1. 原始快照固定为 `e99c89ddb7f4f762b5f9f7243afccaf0061f95e4`，保存在 local_artifacts/upstream/，复制 p2 为 src/。不在课程目录建立 Git。
2. `python3 src/check_analysis.py` 保存原始失败。只替换两处 TODO：math_by_level 对每级累计各 arm 正确 draw 数并除以 4N，再逐题比较 SFT/OPD；ifeval_transitions 以 correct_draws > 0 对每个 adapter 分类。修改后立即运行原检查器。
3. 独立目录 `<remote-workspace>/dda5001-p2-20261205` 安装 Python 3.12 和教师 README 三套固定依赖；下载固定 revision 模型、prepare.py 的基准和评分器。保留环境版本、输入/代码哈希及安装日志。服务器实测 A6000 48 GB 空闲，CUDA driver 570.124.06。
4. 通过指定 P2_* 路径运行原始 `bash run.sh`，完整日志、退出码及起止时间写入独立运行目录；失败保留原输出，不覆盖或冒称完成。未改预算、采样、评分器和教师脚本。
5. 用教师 export_analysis.py 导出，下载全部运行输出和 adapter；远端/本地核对 SHA-256。在本地重新运行原检查器和配对分析，保存 analysis.json；检查 160 个 rollout 及分数覆盖。
6. 根据实测轨迹写英文两页正文报告，贡献栏留空。报告的表格由结果生成；核对 PDF 页面。最终候选保留在 local_artifacts/candidate，贡献空白的版本明确为待补填。
7. 独立 Verifier 检查实现、指标与备份；另一独立 Reviewer 检查实际候选包（根规则规定独立性）。发现问题退回作者，修复后重新检查。用户自行完成外部提交。

## 范围与证据

只修改 Part II，Part I 供参考；本地 Part I results 和 32 GB checkpoints 已存在。无自动 Git commit/push、Blackboard 上传。数据/模型/生成回答不进入 Git；轻量分析、代码、报告源与证据摘要可跟踪。通过单元检查只是自测，不代表训练或独立验收完成。

自动检查包括原 check_analysis、booking_report、analyze_results、文件哈希、ZIP 内容/CRC、报告页数；人工检查包括真实轨迹解释、报告版面和贡献真实性。后续环境问题按实际证据记录；成员贡献已明确留空，不阻塞实验。

## 执行结论（2026-12-05）

实现、默认训练、四项评测、下载、完整分析及两页报告均完成。独立 Verifier `/root/verify_p2` 通过代码、62 输出哈希、全部新回答重评分及分析；独立 Reviewer `/root/review_p2` 通过实际 v2 候选包与 PDF，记录见各角色文档。候选 SHA-256 `1781d9189f9ad66b34ce6b3f3e37fe57c742e015484ccd6114c0d5cfba11f08e`。用户要求的组员/贡献空白保留；技术内容通过，正式提交前需补填并重新核对包。没有上传或 Git 提交/推送。
