# 独立来源核查：教材级重写

执行者：`/root/source_review`，2026-12-02。角色：独立来源 Reviewer；未参与正文创作，未运行课程实验。本文不是成书验收，也不签发独立代码验证结论。页码均为 PDF 文件实际页序，不能用课件页脚的动画合并页码替代。

## 范围与证据边界

已核对 slides 目录 42 份 PDF 的文本提取与各讲/变体内容索引，覆盖 Lecture 1–22、tutorial1、Tutorial2、Part2 Tutorial；阅读 syllabus、HW1–3 原题及 Part I 原始手册。重点对第12–22讲及 Tutorial 的独有知识、数学约定和潜在题型作来源核查。另查看关键公式、手写算例与图像原页渲染：slides2_JY(1) p27、37；slides12_JY 2 p33；slides16_JY p36；slides17_JY p37；slides18_JY(1) p9；slides19_JY p19；slides20_JY(1) p31；slides22_JY p26。其他来源结论主要来自文本提取，不能宣称全部动画页与手写页逐页视觉验收。

Part I 手册实际位置是 `assignments/Final_proj/DDA5001_P1_Project_Handbook.pdf`，并非 src 内；未以学生报告代替教师原件。src/AGENTS.md 与 Tutorial 中安装、训练、上传命令是阅读对象，未当成本任务执行授权。未读取数据、权重或学生个人结果。42 份课件不等于 42 个独立主题：有重复动画、手写补页和较新版本，不能只取最短文件。

## Critical issues

本次只读来源审查中未发现需要处理的数据泄露或原件破坏；尚未检查最终交付文件，故不能判断整书是否存在阻断交付的问题。

## Major issues：教材不得照抄的错误或缺省条件

1. **BCE 双重负号（已视觉确认）**：`slides16_JY.pdf` p36 外层为 −1/n，内层两项也为负，按字面所得是负交叉熵。正确二分类损失为 `−[t log p+(1−t)log(1−p)]`，若 y∈{−1,+1}，t=(1+y)/2。用 y=+1、p=0.9 与 p=0.1 代入即可检查损失方向。新正文用正确式，勘误说明来源而不默默制造不同约定。
2. **AdamW 索引（已视觉确认）**：`slides19_JY.pdf` p19 的当前更新 θ_{k+1} 从 θ_k 出发却衰减 θ_{k−1}；`slides20_JY.pdf` p6 有相同内容。通常应写 `(1−η_kλ)θ_k−η_k mhat_k/(sqrt(vhat_k)+ε)`。解耦衰减与“把 L2 梯度加入 Adam 再自适应缩放”不同，不能说两者一般等价。课件“truly L2”应解释成解耦 weight decay 的教学简写。
3. **Adam 历史量与修正量**：`slides19_JY.pdf` p14 二阶矩展开中倒数第二项写 β1(1−β2)g²_{k−1}，应为 β2；p15 用同一 m_k、v_k 名称覆盖偏差修正，易导致读者下一步递推使用修正后的状态。教材必须保留原始 m/v，另定义 mhat/vhat。p16 无偏解释需说明梯度矩平稳的简化假设，参数变化时不能无条件声称估计当前真实梯度无偏。
4. **VC 样本量算术不一致**：`slides6_JY.pdf` p43–44 的例子写 22,000；`slides7_JY.pdf` p16 例子写 29,300。按该界 dVC=3、ε=δ=0.1，需 `n≥800 log(40((2n)^3+1))`。本次直接算术代入：n=22000 时右侧 28611.771，未满足；n=29300 时右侧 29299.480，满足。与课件“700*dVC”的描述也不相符。建议教材给 29300 或保守30000并完整代入，注明仅是充分界，不是实际必需样本量。
5. **欠定不等于必然零误差**：`slides3_JY.pdf` p36–37、`slides4_JY.pdf` p11–12、`slides12_JY 2.pdf` p28–29、`slides13_JY.pdf` p9–10。n<d 保证列不满秩、不唯一参数可能性；能对任意 y 插值还需 X 满行秩。仅靠 n 与 d 不能判定实际泛化好坏。
6. **PCA 协方差尺度**：`slides14_JY.pdf` p19、25 把 XXᵀ叫协方差，实际上省略了1/n或1/(n−1)，特征方向不变，特征值/解释方差的数值不同。p11–25 必须在定义 X 前说清样本按列、已经中心化；重构必须加回 μ。p33 的 LoRA 是低秩约束联系，不等于先对训练样本做 PCA 或固定 SVD 得到 LoRA 更新。
7. **mask 的数值表示**：`slides21_JY(1).pdf` p34、`slides22_JY.pdf` p12 写 `1pᵀ·(−∞)` 并特约0·(−∞)=0。这不是浮点运算规则，直接乘法会 NaN。教材采用分段定义/布尔填充，并解释按 key 列屏蔽、按 query 行归一化。全屏蔽行也需要另行处理。
8. **LayerNorm 不能漏掉稳定项**：`slides22_JY.pdf` p29 的公式没有 ε，常量向量会除零。给 `sqrt(var+ε)`；γ、β是按特征学习、跨 token 共享的参数，不是为每个 token 单独储存均值方差；仿射输出并不保证零均值单位方差。
9. **局部最优与条件**：`slides9_JY.pdf` p13 “No local minimum”应读作没有非全局的局部最优；p35、`slides10_JY.pdf` p24 的速率带凸性、光滑性、适当步长及存在最优解条件。可分 logistic 无正则时可能只有损失下确界而无有限最优参数。
10. **SGD 无偏与 RR**：`slides18_JY.pdf` p24 的无偏性要求对当前参数条件下均匀抽样。p29–32 随机重排是在一轮内无放回抽样，通常不能逐步套同一无偏推导。p32 将 RR 归为 PyTorch SGD 的实现不精确：数据采样器决定顺序，优化器不决定。
11. **小批量梯度的秩（原页已看）**：`slides17_JY.pdf` p37 外积之和有 `rank≤min(B,输出宽度,输入宽度)`；“usually equals B”不能一般化。softmax+CE 的误差向量分量和为0，因此输出层还有 K−1 的上界。
12. **k-means 与枚举**：`slides15_JY.pdf` p16 Stirling 数是无标签、非空簇划分数，不能和允许空簇的 k^n 个有标签分配混用。p24 单调下降也不代表全局最优，遇空簇、距离相等要定义规则。此前材料中 {0,2,3,9}、初始中心0和3的算例需完整继续：中心(0,14/3)→(1,6)后，点3仍会换簇，最终中心(5/3,9)、WCSS=14/3，不能提前停在(1,6)。

## 变体带来的独有内容与边界

| 来源 | 必须额外检查的内容 |
|---|---|
| slides2_JY(1) p11、19、27、33、37、45 | 基的判定、Hölder 不等式、矩阵乘积作外积和、线代算例、非对称二次型梯度(M+Mᵀ)x、仿射 Gaussian。已视觉看 p27、37。 |
| slides3_JY(1) p14–15、18、21–24、39、42 | 偏置不可忽略；感知机逐步计算；正规方程充分性；残差与列空间正交。 |
| slides5_JY(1) p18–23、40–42 | 次高斯定义与尾界、Hoeffding 推导、固定 f 条件，不把数据选出的模型当预先固定。 |
| slides6_JY(1) p28–29、34 | 单向阈值增长函数、Sauer 引理。 |
| slides7_JY(1) p5、26、30、33、35、43 | 正区间VC例、Bayes 分类器、sigmoid计算、log-odds与界的限制。**p26明确写 Pseudo-dimension (not in exam)**，保留教学补充但不能标必考。 |
| slides8_JY(2) p5、13–18、21 | sigmoid导数、margin/0-1/logistic损失联系、CE含义、缩放分数对分类与概率的不同影响。 |
| slides10_JY(1) p9、16；slides11_JY(1) p3、36 | line search、logistic光滑性、两种动量写法、选择模型后验证误差偏乐观。 |
| slides12_JY 2 p11–20、33 | LOOCV/K-fold过程与更多展开页；ridge唯一解。 |
| slides13_JY(1) p22–23、30 | L1/L2约束几何为何稀疏；soft-threshold推导，不能只背结果。 |
| slides14_JY(1) p15、18、27–28 | PCA均值解约定、AAᵀ投影、trace最大化取前k特征向量的证明。 |
| slides15_JY 2 p5、21、29–31 | PCA矩阵式、固定分配求中心、随机初始化/多次重启/kmeans++。 |
| slides16_JY(1) p21、26、31–32；slides17_JY 2 p16–17 | activation、万能近似前提及例子、非凸性具体例子。 |
| slides18_JY(1) p9–10、29–30 | 两层网络数值前向/反向；cosine schedule；第9页为 d=2,M=2,K=3 的手算例，已看原页。 |
| slides19_JY 2 p5、7、9、13、19–20、24、38 | 动量记号、逐坐标步长、偏差修正解释、AdamW、NS手算/图示。 |
| slides20_JY(1) p19、28、30–31 | 多层链式法则、全连接对图像的代价、卷积局部窗口数值例。第31页使用不翻转卷积核的深度学习互相关约定。 |

## 第12–22讲不可压缩掉的知识与建议题型

每讲建议至少保留“问题从哪里来→符号与形状→小例子→一般公式→推导→读图→完整练习”。例题为自编教学题，不冒充教师预测。

- **12：验证与ridge**。`slides12_JY 2` p11–20解释每折谁训练谁验证、平均误差、选超参后重训；p23–38从欠定/不稳定引出L2，完成梯度与正定性论证、λ→0/∞、与weight decay关系。题：3折数据流图；平均损失与求和损失的 λ 换算。
- **13：Lasso/PGD**。`slides13_JY` p19–26、41–44：不可导为何普通梯度不能直接套、二次上界、标量三分支、逐坐标soft threshold；p27–38正则化强弱、噪声、有效复杂度启发式、data snooping。题：给一步梯度后向量逐坐标阈值；解释L1稀疏几何；测试集反复挑模型的偏差。
- **14：PCA**。p8–25从直线投影/重构误差到θ、μ、A依次求解；p26–32薄SVD与低秩分解；p35–38人脸。题：二维数据中心化、投影、重构；特征值选k；解释方差比例；样本按行/列两种形状转换。
- **15：聚类**。p12目标函数，p18–24交替最小化与单调性，p25初始化，p28 k-medians/球面聚类，p29–31肘部法与矩阵分解。题：至少两轮分配/中心更新并核对停止；不同初值；何时均值改中位数。
- **16：NN**。p12–21广义线性到隐藏层/矩阵表达，p25万能近似，p31–43回归/二类/多类输出与损失搭配。题：无激活多层线性合并、参数量含偏置、ReLU折线、输出维度。万能近似是存在性，不保证梯度训练找到解或泛化。
- **17：BP**。p21计算图；p23 p−onehot；p28输出权重外积；p32 Wᵀ反传；p35 Hadamard激活导数；p36第一层外积；p37–39平均与完整链条。题：一小网络整次前向、CE、所有权重梯度、一步更新，各中间量标形状；说明⊙、点积、外积区别。
- **18：SGD**。p10有限和；p18更新；p24无偏；p26–27步长；p29–32RR；p34动量。题：两样本梯度期望、batch/step/epoch计数、学习率曲线读图、GD与SGD每步成本。噪声可能阻碍固定学习率精确收敛。
- **19：自适应优化**。p7 AdaGrad，p11–19 Adam/W，p24–35 Muon。Muon不能只提名字：B=UΣVᵀ→UVᵀ、p≥q与p≤q的半正交区别、保持奇异方向改变奇异值；p32五步NS及多项式s→as+bs³+cs⁵；p34 Nesterov方向、sqrt(max(1,p/q))形状缩放、隐藏矩阵与辅助AdamW参数分组。题：两步Adam含bias correction；diag(10,1)的正交化；NS是一种近似而非每次精确SVD。p36实验只代表课件所示设定。
- **20：深层网络与CNN**。`slides20_JY` p12–24多层计算、BP、早停与过拟合；`slides20_JY(1)` p27–34卷积、ReLU、池化、完整CNN、自编码器，不能只读提取出的标题。题：3×3图像+2×2核逐窗口计算，输出尺寸、stride/padding、共享参数与局部连接；池化无可学习核；AE与PCA联系和非线性差异。
- **21：attention**。p11 token与embedding；p14–20从词义上下文到加权和；p21 QKV；p23 sqrt(dk)；p25–28 multihead；p30–36 mask。题：给2–3token小矩阵完整算QKᵀ、缩放、mask、逐行softmax、AV；画query行/key列；拼接后W_O恢复d，避免把head平均当拼接。
- **22：Transformer块**。p16 O(n²d)/O(n²)，p19 FlashAttention保持算术复杂度而省存储；p23层结构；p25–26 gated FFN的SiLU/up/逐元素乘/down；p28 residual；p29LN；p32RMSNorm；p35pre/post norm；p37两支梯度相加；p38整层计算含O(nd dMLP)。题：n翻倍的成本、attention跨token与FFN逐token的区别、LN与RMS手算、残差梯度、各矩阵参数量。

## Tutorial 与项目基础必须补齐

- `tutorial1_slides.pdf`：工具、prompt、读仓库、实现与独立验证的学习工作流可作为附录。命令只是教学例子；不需要执行安装、联网、上传以“覆盖课件”。工具宣传不能替代算法解释。
- `DDA5001_Tutorial2_Slides.pdf` p5–8 和 Part I handout p3–4：字符tokenizer（PartI为65字符）、输入/目标错开一位、条件概率链乘积、取log变CE求和、teacher forcing与生成时自回归区别。题：序列ABCDE的输入ABCD、目标BCDE及因果mask；总NLL/总预测token数，不混同每条序列等权平均。
- Part I handout p6–7：7个TODO涉及mask、shift、优化器接口、梯度累计后step、绘图；比较三个优化器×两学习率，其他设置一致；比较last终点而非不同预算的best。只解释实验设计与读图，不声称这次材料编写跑了六组实验。
- `Part2_Tutorial.pdf` p4：LoRA `W0+α/r BA`，形状、冻结W0、只训练A/B、参数量r(d+k)、rank≤r。
- p5–8：response-only loss；SFT沿教师固定prefix学习onehot；OPD沿学生自身prefix，教师top128集合上**师生都重新归一化**，采用forward KL(q_teacher||p_student)，不可反写成reverse KL或全词表KL。题：三个token截断后重归一化和KL手算。
- p9：n=4的无偏pass@k估计；题c=1时pass@1=1/4、pass@2=1/2、pass@4=1；不能将四次正确数平均等同pass@4。
- p11–12：按难度分组、同题配对比较与retained/lost/gained/still_failing。题：两模型同样总体分数仍可能在不同题上成功；pass@4转移按题计一次，不能按draw重复计。

## 作业提供的重点题型（按原题核对，非考题预测）

- **HW1** `assignments/hw01/requirements/DDA5001_HW1.pdf`：p1–2满列秩正定性、满行秩SVD的所有最小二乘解与ridge；p3–5 Laplace→L1、作业特定Huber（内部为z²/(2μ)+μ/2，外部|z|）及梯度；p6–7感知机收敛证明的margin、范数、误分类次数，注意sign(0)=+1；p8–9 pocket当前权重与历史最好权重，训练误差单调不代表测试误差单调。SVD的U1ᵀ为n×d时U1ᵀU1=I_n是正确形状，不应误列勘误。
- **HW2** `assignments/hw02/DDA5001_HW2.pdf`：p1–2 softmax平移不变但缩放不变仅限argmax、Jacobian；p3–4链式法则推导p−target、矩阵梯度与平均因子、手写GD；p5–7 Legendre正交、归一化系数、干净target上的population error与带噪测试误差区别、固定n时模型复杂度及ρe=Eout(f10)−Eout(f2)。
- **HW3** `assignments/hw03/requirements/DDA5001_HW3.pdf`：p1–3 ridge平均损失导致(XᵀX+mλI)^{-1}Xᵀy，若题目正则化全θ则截距也罚；CV每折m为8，最终重训m为10；p4–5 PCA人脸10304×400按列，均值和重构加回、所有像素MSE；p6–7 A单层线性/B两层仿射/C带ReLU的对照与参数量、同一损失接口、验证挑checkpoint、不重复softmax。

## 行政来源矛盾与考试边界

- Syllabus p2说Part I个人完成，原始Part I手册p4、p7明确改为至多两人且“no longer an individual work”，Tutorial2采用同一小组口径。属于版本更新；教材不要复述旧规则为当前要求。
- Syllabus p3列期末占52%，slides1_JY(1) p28说明全部课程内容。它不能覆盖 slides7_JY(1) p26的明确“pseudo-dimension不考”标记。没有找到限定只考若干讲的依据，不能自行删掉后半学期或Tutorial概念。
- 项目具体deadline、模型品牌状态与工具版本不是理论结论。课件中现代模型采用某优化器等说法只能归为课件举例，未开展联网事实核验。

## Submission checklist / Final readiness

| 项目 | 结果 |
|---|---|
| 一手材料定位、42份slides变体索引核对 | 已完成 |
| 关键来源错误、遗漏题型、12–22讲/Tutorial覆盖清单 | 已完成 |
| 所有原页逐页视觉核查 | 未完成；仅上列关键页视觉检查，不冒称全面 |
| 新教材正文覆盖与数学逐式核对 | 未检查，正文仍由作者编写 |
| 新教材PDF版面、图示、零基础连续阅读 | 未检查，待独立成书审查 |
| 代码实验验证、作业提交包 | N/A，本任务为理论教材来源核查 |

**Final readiness：Not ready（针对成书验收）**。本次来源清单可供作者修订；已知来源错误必须避免进入新正文，之后须由未参与创作的独立角色检查实际TeX/PDF。不得把此文件当作“新教材独立验证通过”的证据。
