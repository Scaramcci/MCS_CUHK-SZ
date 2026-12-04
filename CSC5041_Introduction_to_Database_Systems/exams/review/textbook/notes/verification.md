# 独立技术验证 v1（2026-12-02）

执行者：`/root/technical_verify`；未参与教材创作或后续 Reviewer 工作。只读被测正文与原件，未修改正文。

## 输入与证据

读取根 README、AGENTS、课程 README、HW02 README、agents/verifier.md；课程路径未发现下级 AGENTS。当前分支 master。HW02 原始 PDF 内容已核对（Q1 pp1、Q2 pp2、Q3 pp3），Tutorial3 原题已核对。直接从六份原始 PPTX 重新抽取选定页文本并哈希，记录在 `results/verification/v1/source-excerpts.txt`、`source-hashes.json`；图像页通过当前原件渲染的 Index 页27/28/30/33/34/38/40/41/54/62/63、Trans1页30/31/35/40/44/45视觉核对。对图表抽取缺失未以文字替代视觉读取。

正文受检版本：
- `chapters/09.tex`: `b9a315b37d2ca3e92a0c80b3cd3c8f45098cd2e11132b03e8246e79ac98fd16a`
- `chapters/10.tex`: `123de69417908dfc0dac39bc6469bbc7806ecb8aaa378ae289240ae777de0e07`
- `chapters/11.tex`: `0703e919b4ea68de2ee6dccd8a5cd1148673fe50be9e00d64564e4a3b08fa1a1`
- `chapters/12.tex`: `9a904def1f0b625edc474cc5d7436068450cddfdfdb534169d1d06400ab2418d`
- `chapters/13.tex`: `8f2a00c9768cfdd67f490b41f3cee0e98f0e11a17159a2f5bda5444b5e186577`
- `chapters/14.tex`: `997b8e69c1f77a8d526a9c1428eb0845a4f00ebfebe58509de4dd38ea7d632b5`

实际执行：在仓库根目录运行 `python3 CSC5041_Introduction_to_Database_Systems/exams/review/textbook/results/verification/v1/verify.py`，Python 3.15.2，退出0。代码与原始 JSON 均留存在该目录，54项断言比较均通过。

## Passed checks

- 属性闭包、候选键完整枚举：选课宽表、ACD/BCD例、Tutorial3的AC/AE、HW2的PTVX/PWVX。
- Tutorial3及课件ABCDEG最小覆盖不可约性、所有属性子集闭包等价；HW2六条最小覆盖针对全部512个属性子集比较闭包，全部等价。
- 全投影依赖枚举下的范式判断；Tutorial3三表3NF、四表BCNF路线及保持依赖差异；HW2六表综合方案不仅3NF而且均BCNF（不要求作者升级该表述），无损且保持依赖。
- chase直接计算Tutorial3两条路线、ABCDEG分解、SHIPPING两条路线及AB/BC/CD示例；结论与正文一致。
- B+树按正文d=2与等值右行约定检查每个节点占用、孩子数量、相邻路由边界、叶同深、键集合：插8、删19/20并借24、删24并根收缩均正确。非根内部最少2键约定已明确，不套混另一种order定义。
- 可扩展哈希模8分桶与线性哈希拆next=0均正确；页容量38、100记录3页的算术正确。
- HW2原调度优先图恰为全部6条有向边；rigorous锁模拟到t9，等待边1→3、3→2、2→1，不能在名义提交时刻释放尚被阻塞的事务锁。
- 缓存用独立的每页访问时间与进入时间实现，不复用作者原作业脚本。3帧长序列LRU、MRU、FIFO均10次缺页，完整逐步结果见 `cache-traces.md` 与 JSON；正文短序列三种最终集合正确。

## Failed checks / Required fixes

1. `14.tex` 中 `\term{steal}` 和 `\term{no-force}` 缺第二参数。该宏会把后续中文逗号吞入第二参数，造成术语排版错误。由作者补齐中文/英文两参数，再编译核查。
2. `13.tex` 删除段“第三个右子树叶 [19,20,22]”定位语句错误。该节点是右子树第一个叶（全树第四叶），请改为准确位置。
3. Trans1第40页的视图可串行化非单调性与无盲写时的关系尚未在受检14章体现。若按用户全PPT覆盖目标，应增加解释和原例。此项是覆盖缺项，不属于已经给出算法的计算失败。

## Warnings / 范围

- 本轮验证是理论文档关键例题及部分原件对应检查，不是对全746页逐项覆盖认证，也不是零基础阅读体验最终审查。
- 尚未接收最终PDF，不签发编译、全页版面或最终交付包通过结论。
- 未执行数据库服务器或真实并发/崩溃实验；锁、缓存、FD为独立离散模型验算。54项通过不能替代数学定义的全部证明，也不能认证任意未来例题。
- 若作者修改受检章节，以上输入哈希失效，需要对变更重新核对；未修改正文的报告部分仍为当时状态记录。

## v2 补核（2026-12-02）

已读取确认 v1 三项修复。独立补核 HW2 Q1(4) 指定三表投影、chase、满足原FD的反例与依赖保持；结果为有损、不保持依赖。完整证据及当前输入哈希见 `results/verification/v2/findings.md`、`result.json`、`check_specific.py`。另确认12500→125→2→1四层估算和249键/250孩子容量计算正确。新增验证不签发全册覆盖或最终PDF通过。
