# HW06 独立技术验证

Verifier: `/root/verifier`，2026-12-06。未参与六个函数的实现，也未修改被测代码、教师测试、报告或提交包。

本轮结论：**六个 collective 实现通过本地独立正确性验证；补充的 EC2 数据、代码版本、计算和绘图证据亦通过独立复核。最终交付包由另一独立 Reviewer 审查。**

## 输入版本与方法

依据 `Assignment-6.md` Part 1 / Getting Started 2–4，以及 `notes/plan.md`。
受检目录为 `src/Assignment-6`。所有 collective 文件及网络层、教师测试的 SHA-256 见 [summary.json](../results/verification/local-v1/summary.json)。验证前后源码哈希一致。

环境：Python 3.14.7 (Anaconda)，Linux x86_64；使用本作业 `.venv`。去除系统 `PYTHONPATH`，禁用 pytest 自动插件发现；端口适配重验和扩展确认运行使用 `OPENBLAS_NUM_THREADS=1`。前者绕开无关 ROS 插件，后者限制数值库线程数；不改变 collective 逻辑或断言。

## Passed checks

- **全部 71 项教师测试断言通过**（81.22 秒，退出 0），包含六个评分组件及两个参考组件。此次仅通过验证目录中的 `ports_plugin.py` 调整教师 `_find_free_port` 的运行时端口选择；原始测试文件未编辑。使用 28000–31000 区间连续八端口，逐个测试递增端口块，避免本机临时端口冲突。不可表述成“本机原样教师测试 71 项通过”。[完整输出](../results/verification/local-v1/teacher-adapted.txt) · [命令及哈希](../results/verification/local-v1/adapted-run.json)
- **独立扩展 TCP 检查全部通过**：N=1/3/5/7/8，空数组和空 bytes，轮换非零 root，rank 顺序 scatter/gather，负数与二进制精确小数归约，三轮连续混合调用，原数组不变、返回数组不共享输入内存。最大数组为每 rank 524288 个 float64（4 MiB），N=8，覆盖环通信中超过小消息缓冲规模的数据。扩展数据是验证用合成输入，绝非 EC2 性能测量。[独立测试源](../results/verification/local-v1/extended.py) · [最终确认输出](../results/verification/local-v1/extended-confirmed.txt)
- 源码检查确认：broadcast/reduce 使用相反方向的二叉树级别；root 相对索引正确；scatter/gather 保持绝对 rank 顺序；tree allreduce 复用 tree reduce 与 broadcast；ring 使用 `sendrecv`，reduce-scatter 阶段相加、allgather 阶段替换。
- `network/comm.py`、`tests/test_correctness.py`、四个 benchmark 脚本与教师 ZIP 原件逐字节哈希一致。[原件一致性记录](../results/verification/local-v1/run.json)

## Failed checks / 环境问题

原样本机教师测试真实运行得到 **26 passed、2 failed** 后被中断（退出 2，175.45 秒）。两个失败均在通信连接初始化阶段出现 `OSError: [Errno 98] Address already in use`，另有继发 `Missing send connections`，并非数值结果断言失败。[原样失败日志](../results/verification/local-v1/teacher.txt)

教师 `_find_free_port` 只绑定一个随机 base port，再立即释放，不能保证 base+1…base+7 可用。本机临时端口范围为 32768–60999（[记录](../results/verification/local-v1/ephemeral-range.txt)），并发连接可能占用这些端口。以上失败与此分配方式一致；通过连续低位端口分配后 71 项全部通过。未改教师网络层或测试来隐藏失败。

## Warnings / 未覆盖项

- 本轮为本地多进程 TCP 正确性验证，不代表 EC2 N=4/N=8 性能实验完成。
- 64 MiB 的正式 benchmark、ping-pong 数据、alpha/beta 拟合、异常点与报告图表尚待实机证据，后续需单独核对。
- 教师接口前置条件为 float64、各 rank 形状一致且 ring 长度可整除；未要求或声称对各 rank 不一致的非法输入提供分布式故障恢复。
- 未审查 submission；最终包由不同独立 Reviewer 审核。

## Required fixes / 下一阶段

当前验证范围内没有需要修复的算法问题。实现者应保留端口失败说明，实机可优先运行原样教师测试，并在取得 EC2 运行证据后交回核对。不得修改已验证源码后沿用本结论；若修改，需重新确认相应哈希与验证。


## EC2 实测证据独立复核（2026-12-06 补充）

本节更新上文本地阶段列出的实测待核对项。Verifier 未亲自重新 SSH 运行性能实验；本节是对真实下载文件、逐 rank 运行日志、上传源码哈希及派生计算的独立检查，并实际重新运行绘图。不能表述为独立重测 EC2 性能。

### Passed checks

- 原始 CSV 为 `pingpong_20261206T110449Z.csv`、`benchmark_N4_2026-12-06T110529Z.csv`、`benchmark_N8_2026-12-06T110654Z.csv`。输入 SHA-256、验证脚本、命令与结果见 [ec2-v1/summary.json](../results/verification/ec2-v1/summary.json)。三个文件与 author analysis 的输入哈希完全一致。
- Ping-pong 有完整八个指定大小，轮数分别符合教师规则；客户端退出 0，下载 CSV 与客户端 stdout 逐字节一致。所有 RTT 为正、min 不超过 median/mean，标准差非负。
- N=4 和 N=8 各有 44 行，四个算法各 11 个大小，完整覆盖 64 B–64 MiB，无重复算法/大小记录。所有轮数符合教师脚本；时间为正且 min≤median/mean；每个文件只有一个有效 UUID，两次 UUID 不同。元数据标示 t3.small、us-east-1a，rank0 实例与 inventory 一致。
- 对应正式运行 `20261206T110527Z-benchmark4` 和 `20261206T110652Z-benchmark8` 中所有 rank 退出 0，stderr 为空，rank0 成功完成日志指向选定文件及 UUID。inventory 中八个实例 ID 与私网地址均互异，类型/AZ 一致，Python 3.12.3。上传记录中八台的 13 个源码哈希均与本地相同。
- collective 哈希与前次独立本地验证完全相同；network、tests 与全部 benchmark 脚本仍与教师 ZIP 原件相同。云端作者自测的原样教师测试输出为 71 passed in 73.60s、退出 0；此项仅复核作者的实机日志，不冒称由 Verifier 在 EC2 重跑。
- 未调用作者分析函数，独立用 CSV 的最小探针 RTT 作截距并计算固定截距最小二乘斜率，得到 **alpha=93.25 us，beta=2.4939771434948144 ns/byte**。独立重算每个测量点的模型预测、带符号偏差、broadcast 比值、理论渐近比值、交叉区间，与 `results/analysis.json` 全部一致。
- N=4 与 N=8 的实测 allreduce 交叉均位于 262144–1048576 B；理论交叉分别为 29912.0624239 B 与 70381.3233504 B。
- 使用教师脚本在独立输出目录实际重生成图表。沿用原绘图命令精度 `--alpha-us 93.25 --beta-ns 2.49397714349` 后，全部六张 collective 图与 working 图逐字节一致；ping-pong 图也逐字节一致。另用完整精度 beta 的复现使 N=4 理论图有 8 个栅格像素不同，此差别来自数值输入尾数精度，无需修改原图。[绘图日志](../results/verification/ec2-v1/plot-command-precision.txt)

### 失败记录与解释范围

- 首次 N=8 运行 `20261206T110606Z-benchmark8` 因 rank7 端口已占用而失败，日志保留，不属于当前选定 CSV 的成功运行；随后独立 run ID 的重试各 rank 全成功。
- Ping-pong server 退出 1：它先记录正式客户端（rank1）测量完成并继续等待，然后接受来自 rank7 的第二连接，该连接在消息头读取时关闭，造成 `ConnectionError: peer closed mid-message`。教师客户端的 `(0).to_bytes(8, 'big')` 终止标记是正确的。完整测量客户端已正常结束，因此不能将后续异常写成测量失败或教师结束标记 bug。残留 netcheck 是第二连接的可能来源，但仅凭日志不能确证具体进程。
- CPU credit mode 的 Unlimited 一致性来源为主会话控制台只读检查记录 `results/ec2-console-check.json`；本 Verifier 未独立访问控制台，不把该记录当作独立 API 再查结果。使用同学账户经 TA 允许是用户在会话中的确认。

### 结论与交接

本次数据完整性、源码对应关系、模型计算与图表复现检查未发现需修复问题。保留上述真实失败/重试记录及解释边界。结果可交给独立 Reviewer 核对报告与实际提交包；本结论不包含最终包批准，不代表已提交 Blackboard。
