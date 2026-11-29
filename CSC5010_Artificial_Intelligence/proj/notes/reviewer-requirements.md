# 四个项目的独立要求审计

执行者：`/root/requirements_reviewer`（独立 Reviewer，未参与实现、报告创作或 Verifier 工作）。日期：2026-11-29。此记录是要求审计，不是最终包通过结论。

检查输入：`requirements/` 内全部 PDF、两个 Python runner、TransformerALL.zip；Project1or2.rar 的完整解压副本 `data/originals/Project1or2/`，含 PDF、Read Me、评估模板和嵌套 `yue_evaluation_results.zip`。未发现课程/项目下额外 AGENTS.md 或项目 README。已读取根规则、课程 README 和 reviewer 角色规则，使用 anti-defensive-writing 原则并保留全部影响验收的事实。

## Project 1 / Project 2

| 要求 | 原件位置 | 验收内容 |
| --- | --- | --- |
| 使用 PyTorch、NLTK Reuters，按指定仓库 chp5 训练 CBOW | `projects1and2-details.pdf` pp.3–5；`Project_1_and_2_evaluation_Yue_Lin.pdf` p.8 | 真实训练、词向量输出、代码说明；默认 10 epochs（短运行只用于功能检查） |
| 普通 Skip-gram 和 SGNS | `projects1and2-details.pdf` pp.6–7 | p.7 在 Training the Models 下并列列出普通 Skip-gram (a)、negative sampling (b)，没有将 (b) 标成 optional。为完整覆盖，应运行两者并使用同样评价方法；不能把 SGNS 当作普通 Skip-gram 的无说明替代 |
| 不包含 GLoVe | Yue Lin 修订版 p.2；P3/P4 overview p.2 | 不需 GLoVe 训练 |
| 50 个指定查询词，各取 10 个近邻，排除查询本身，计算每词均值和全体均值 | `Read Me.txt` 的 KNN 段；`evaluateCD.py`；Yue Lin pp.12,16 | 全量 50×10 结果及均值，语义评论不能仅凭余弦数值判断 |
| 用学号初始化随机种子，从 50 词随机选四词，展示四幅图并评论 | `Read Me.txt` KNN 段；`evaluateCD.py` `my_four_words_query` 注释；Yue Lin pp.16–18 | 同时展示 CBOW 与 Skip-gram，解释近邻关系及不合理近邻。用户允许个人信息先空，故可以先临时抽样，但不能宣称满足学号抽样要求；补填学号后需重抽样、重写相关讨论并重审 |
| SimLex 全体可评估词对的 Spearman；随机 20 词对，显示 cosine 和 `(cos+1)*5` | `Project 1 and 2  Evaluations.pdf` pp.1–2；Yue Lin pp.19–23 | 记录全部行数、OOV 与实际分母；报告每对依次列 CBOW 结果及一段评论、Skip-gram 结果及一段评论、二者比较一段。p.20 的 10-pair 示例被 p.23 更明确的 20-pair 要求覆盖 |
| 词类比，`D_pred=B-A+C`，按 cosine 检索，排除 A/B/C，计算准确率，随机 10 个例子 | `Project 1 and 2  Evaluations.pdf` pp.2–4；Yue Lin pp.24–26 | 正确 OOV 分母；不能沿用示例的 8591 或正确数；保留各类别统计 |
| 64维向量折线图，预测向量和检索得到的词向量 | Yue Lin pp.24,27–28；`Analogy Reasoning Evaluation details.pdf` p.1 | p.28 至少五个语义类各取一例；p.26 写 each category。覆盖全部14类可消除措辞歧义。独立说明文档建议预测向量与真值向量，故可画三条线同时包含预测、检索、真值 |
| 报告含每步截图、已安装库的版本、代码理解、运行输出分析、评价代码/结果/例子/分析 | 嵌套 `yue_evaluation_results.zip/yue_evaluation_results/project1and2_yue_slides.pdf` p.20 | 截图必须来自本次真实运行；教师/往届结果不可作为本次结果 |

## Project 3

| 要求 | 原件位置 | 验收内容 |
| --- | --- | --- |
| THUCNews 十分类，类别顺序固定，50,000 句、90/5/5，三个集合无内容共享 | `Transformer3.pdf` p.1；`Project 3-theory-run-requirements1.pdf` pp.18–19 | 数据原包与无共享内容要求冲突，见下文；必须记录处理方式与最终样本数 |
| 六个 epoch，各 epoch 验证 loss/accuracy，训练后测试 loss/accuracy、分类准确率/混淆矩阵及案例 | `Transformer3.pdf` p.1；theory pp.20–21 | A/B 两组都真实运行；报告含完整运行输出截图和测试结果 |
| A 原文无文本预处理；B 去标点等文本预处理；比较测试准确率 | theory pp.3,22 | 固定相同划分与训练设置，并记录 B 的确切规则 |
| 输出 `taskA.misclassified` 与 `taskB.misclassified` 的全部错分句子 | theory pp.3,22 | 文件应保留原句、真实类别、预测类别和稳定 ID，支持两组按原样本比较 |
| A错/B对三例，B错/A对三例，分别解释 | theory pp.3,22 | 必须来自本次预测集合；该任务标注30% grade；解释应区分观察与推测 |
| 可选结构调整、训练策略、先进技巧 | theory pp.3,22,30 | 不必做；p.23–30 是示例，不是必须复刻的结果或超参数 |

## Project 4

| 要求 | 原件位置 | 验收内容 |
| --- | --- | --- |
| 同时运行 SST-2 和 MRPC，4 encoder layer 预训练 BERT，fine-tune 2 epoch | `Bert_how_to_run.pdf` pp.1–2；`NPL Project 4 tasks.pdf` pp.3,6,9；`mrpc.py`、`sst2.py` | 原 runner 为 prajjwal1/bert-mini，tokenizer 为 bert-base-uncased；保留真实两轮验证与保存模型证据 |
| 各轮验证，报告最终 epoch 的验证性能，五个 practical examples 的截图 | how-to p.2；tasks pp.6–9 | MRPC 原代码为 train[25:30]，SST2 为 train[:5]；展示文本、预测、真值及是否正确。明确这些是训练示例，不当成验证准确率 |
| 不使用隐藏 test 充当有标签评估 | how-to p.2；tasks p.9 | 报告验证集指标，不能将其称 test performance |
| 运行40%，两个 NLP 任务评价各30% | tasks p.9 | 两个任务都不可省略 |

## 冲突、缺失与处理建议

1. **学号尚空。** 用户允许个人信息空置，但 KNN 随机示例明确依赖学号；临时 seed 不能标成教师 seed。训练和全量评价不依赖学号，可完整执行；个人化示例及最终 Ready 需要补填或用户明确接受此偏离。
2. **THUCNews 原包跨集合重叠。** 对原 ZIP 的文本逐行只读计数：train 45,000行 / 44,899唯一标题，dev 2,500 / 2,499，test 2,500 / 2,500；train∩dev 16个标题，train∩test 3个，dev∩test 0。建议保持测试集，训练去重并移除与验证/测试共享标题；报告准确列出最终数量，说明无法同时保持精确45,000条和原数据无泄漏。B 预处理可能产生新的重合，也应检查。
3. **P4 指标文字写反。** how-to p.2 和 tasks p.6 写 MRPC accuracy、SST2 accuracy+F1；但 tasks p.7 的 SST2 截图只有 accuracy，p.8 的 MRPC 截图含 accuracy+F1，且原 `load_metric('glue',...)` 与后者一致。两任务都输出 accuracy+F1 最稳妥，说明额外 F1 的正类定义。
4. **SST2 标签文字反向。** how-to p.1 声称0正/1负；tasks p.7 示例及实际 GLUE 标签为0负/1正。以下载数据的 label metadata 为依据，并在报告注明文档笔误；不要反转训练标签。
5. **未发现固定报告语言、页数、命名、四个独立 ZIP / 一个合并 ZIP、必须提交模型权重、截止日期、AI 使用限制。** 可以按用户要求准备 ZIP，报告+可运行代码+依赖/数据获取说明+必要结果是合理交付方案；不能把这些方案写成教师规定。教师原件不应复制进入提交包，除非运行必需且有依据。
6. **SGNS 没有 optional 标签。** 本审计建议完成普通 SG 和 SGNS 两者；若省略必须明确为要求解释上的未决项，不能声称完全覆盖。
7. **资料中示例自身有误。** Read Me 类比示例和独立类比说明里存在词项误植；以明确的 A:B::C:D 定义及 `D=B-A+C` 为准。示例分数只解释输出形式，不是验收阈值。

## 检查方式与状态

所有 PDF 已按页提取文本；关键图像页已渲染检查：P1/P2 details p.7，Yue Lin pp.16–17,23–24,27–28，P3 theory p.3 及 pp.23–30，P4 tasks pp.7–9。P3 后部图像页确认为范例，未发现隐藏的新必做任务。

当前 **未审提交候选，未检查实现/报告，也未代替独立 Verifier**。最终 readiness 不适用；下一步是作者完成后，由独立 Verifier 执行技术验证，再交本 Reviewer 检查实际 ZIP、PDF 版面、要求覆盖和哈希一致性。
