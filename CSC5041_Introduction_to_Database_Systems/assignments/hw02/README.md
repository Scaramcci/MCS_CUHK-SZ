# CSC5041 Assignment 2

## 要求与来源

教师原件：[Assignment_2_Questions.pdf](requirements/Assignment_2_Questions.pdf)，共 4 页，已提取文字并逐页查看。

| 原文位置 | 要求 | 答题检查 |
| --- | --- | --- |
| 第 1 页 Q1，5 分 | 闭包、全部候选键、最高范式、最小覆盖、3NF/BCNF 分解、无损连接与依赖保持 | 展示推导，并分别证明无损与保持依赖 |
| 第 2 页 Q2，5 分 | 冲突可串行化、rigorous 2PL、等待图 | 区分原调度优先图与加锁后的等待图，记录阻塞与持锁 |
| 第 3 页 Q3，5 分 | LRU、MRU、FIFO 的逐次置换与缺页比较 | 每个策略 16 行，包含缓冲池内容、淘汰页和 hit/miss |
| 第 4 页 | 课程网站提交 PDF；文件名为自己的学号加 `-Assg2.pdf` | 最终只准备所需 PDF，由用户上传 |

截止：2026-12-10 23:59（第 1 页；原件未注明时区）。第 4 页规定每迟交一天（24 小时）扣 final mark 的 5%，超过三天不评分。

## AI 使用与当前进度

第 4 页 “Use of AI Tool” 允许 AI 帮助理解问题或提供提示，并明确写道：“Submitting work that was produced wholly by an AI will be treated as academic misconduct.”

已完成四页英文 **AI 生成参考解答**：[PDF](report/226040255-Assg2.pdf)、[LaTeX 源文件](report/answers.tex)。用户在后续指令中明确要求完整 AI 解答；这不会改变教师的提交规则。按用户后续要求，PDF 首页已去掉 AI-generated reference solution 标注；生成来源记录保留于此，当前不标记为学校提交 Ready，未上传。

原有[解题提示与自查表](notes/study-guide.md)保留。全部题目已完成推导与作者自查，独立内容审查记录见 [notes/review.md](notes/review.md)。

参考 hw01 的 `report/answers.tex`：沿用按题号组织、简明推导、清晰表格的形式；hw01 的答案和命名不构成本次作业要求。当前课程 README 的材料清单较早，任务要求以本次教师原件为准。课程目录及本作业路径未发现附加 AGENTS.md；hw01 与 hw02 原无作业 README。

## 产物与复现

- `report/226040255-Assg2.pdf`：四页英文参考解答，学号沿用 hw01 文件名；并非已确认符合教师 AI 使用要求的提交物。
- `report/answers.tex`、`report/replacement-tables.tex`：正文与逐步置换表。
- `src/check_answers.py`：标准库脚本，穷举属性闭包与投影，检查最小覆盖、范式、chase、置换过程和优先图。
- `results/self-check-v1.json`：实际运行输出；属于作者自查，不冒充独立验证。
- `results/build-record-v4.json`：输入/输出哈希、环境、编译命令与状态。

在 hw02 目录复查：

```bash
python3 src/check_answers.py
cd report
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=../results answers.tex
```

脚本输出三种策略的完整逐次记录；表格源文件与该输出逐行对应。编译输出为 `results/answers.pdf`。现有交付 PDF 的受检哈希见构建记录；修改后须重新编译、渲染和审查，不沿用旧结论。

## 工作记录

- 日期：2026-11-29；执行者：主会话（Planner / 学习辅助写作者）。
- 当前分支：master；修改范围仅 hw02，保留其他课程已有未提交改动。
- 输入：上述教师原件、根规则、课程 README、角色说明与 hw01 排版源文件。
- 已执行：`pdftotext -layout` 提取全部原题；`pdftoppm -scale-to 1400 -png` 渲染四页并查看。均成功。
- 后续完成：Q1 全部推导、Q2 两种图与加锁序列、Q3 三张 16 行置换表；Python 自查通过，LaTeX 编译成功，四页均已查看，无溢出版面警告。
- 首次编译命令工作目录不正确，重定向失败且未开始编译；改正工作目录后成功，详见构建记录。
- 当前交付为 AI 参考解答，未组装学校 submission 包，未声称提交合规或教师认可。

## 2026-12-05 精简版

将长段落改为公式、依赖与键表、锁状态表及 LRU/FIFO 差异表，保留全部小问的结论和证明要点。正文与 PDF 仍为四页。旧版源文件和 PDF 保存在 `results/history-v3/`；新版编译与逐页目视检查完成，独立复查记录见 `notes/review.md` 的 v4 小节。
