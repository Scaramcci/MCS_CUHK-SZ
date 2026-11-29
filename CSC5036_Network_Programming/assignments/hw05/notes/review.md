# hw05 最终候选独立审查

Reviewer：`/root/reviewer`，2026-11-29。未参与实现，也不是本轮 `/root/verifier`。本轮仅审阅原件、实际 ZIP、实现和独立验证记录，没有修改被审代码或重新运行技术测试。写作遵循 anti-defensive-writing，保留影响就绪结论的环境缺口。

## 结论

**Ready：实际提交包、独立本地验证及指定 EC2 实机运行证据均已完成审查。**

初审因 EC2 运行待完成而记为 Blocked；2026-11-29 实机证据补齐后，本 Reviewer 对同一包复审更新为 Ready。源码与 ZIP 未变化。

受检包：`submission/226040255_hw5.zip`，40,351 字节；SHA-256：
`bbcea1e9de8ef3e4bf0a918a08df0aecce84fcb1d563e5b1dc98c18d54fee18e`。

## Critical issues

未发现。实际包无私钥、凭据、缓存、二进制、额外测试、README、报告或内部角色记录；ZIP CRC 检查通过。未发现伪造输出、测试特例硬编码或包内版本混用。

## Major issues

无未解决项。先前缺少指定 EC2 运行证据的问题已关闭：实机日志确认 t3.small、Ubuntu 24.04.5 LTS x86_64、系统 Python 3.12.3、gcc 13.3.0（C17）。Learner Lab 账户归属基于用户提供的课程实例上下文。主会话执行运行，独立 Verifier 已复核版本及完整输出，本 Reviewer 再核对实际 ZIP 与证据。

## Minor issues / 已知边界

无必须修改的包内容问题。配套 cJSON 不支持嵌入 NUL 的字符串，当前实现明确返回执行错误，避免静默截断；字面量反斜杠输入通过复验。未把该限制描述为任意 JSON 值均可保真往返。保留教师原有 helper 与函数实现；malloc 失败注入、EINTR 信号注入不在已执行验证范围。

## Submission checklist

| 原文要求 | 实际核对 | 结果 |
|---|---|---|
| Submission Guidelines §2–3：文件名和根目录 | `226040255_hw5.zip`，唯一顶层 `Assignment-5/`，无额外父目录 | 通过 |
| Submission Guidelines：15 个指定源码 | 将 ZIP 名单与原始 ZIP 去除 README/目录后的名单作集合与数量断言；恰好 15 项 | 通过 |
| Project Structure：只改指定四文件 | 其余 11 文件逐字节等于原 ZIP，指定四文件之外无修改 | 通过 |
| 提交版本一致性 | ZIP 全部 15 源码 SHA-256 等于 `results/verification-20261129-r2/hashes.json`，也等于当前 src | 通过 |
| Protocol / Part 1 | 完整 TCP 收发、EINTR 分支、4 字节大端前缀、断连清理；独立分段与 EOF 测试有证据 | 通过（覆盖范围内） |
| Part 2 | 注册/重复及满表拒绝、格式校验、派发/错误响应、串行 accept、请求/结果/响应释放 | 通过（静态审查及独立证据） |
| Part 3 | 请求编码、完整帧收发、五类异常、状态维护、重连；检查教师输出及假服务端测试记录 | 通过（覆盖范围内） |
| Part 4 | 九包装、参数数量/类型、整数溢出和除零检查、返回值所有权 | 通过（静态审查及独立证据） |
| Testing | r2 扩展检查通过；实机教师 main/test/benchmark 原样顺序运行，读取逐项结果且无失败标记 | 通过 |
| Required Experimental Environment | EC2 环境日志和 run.json 满足配置；15 个实机源码哈希与 ZIP/r2 完全一致 | 通过 |
| 依赖限制 | 标准 C/POSIX、原配 cJSON、Python 标准库；原 Makefile 不变 | 通过 |
| Report | 教师明确不要求且禁止入包 | N/A，包内无报告 |
| Bonus | 可选 20 分，未提交 bonus 实现或声称性能加分 | N/A，本候选覆盖基础 100 分任务 |

## 确切包清单

所有路径均以 `Assignment-5/` 为前缀：

```text
client_app/benchmark.py
client_app/main.py
client_app/test.py
rpc_lib/c/include/cJSON.h
rpc_lib/c/include/rpc_connection.h
rpc_lib/c/include/rpc_server_stub.h
rpc_lib/c/src/cJSON.c
rpc_lib/c/src/rpc_connection.c
rpc_lib/c/src/rpc_server_stub.c
rpc_lib/python/rpc_client_stub.py
rpc_lib/python/rpc_exceptions.py
server_app/Makefile
server_app/functions.c
server_app/functions.h
server_app/main.c
```

逐文件哈希见 [包清单](../results/package-20261129T063419295364Z.json)，本 Reviewer 已重新计算并与包和 r2 记录逐项比对。教师独立 Markdown 与 ZIP 内 README 字节一致；本目录没有下级 AGENTS 文件。源码阅读来自实际提交 ZIP，而非只审 src。

实机复审详情见 [final-review.md](../results/ec2-20261129T064519Z/final-review.md)。用户可提交当前包；若包发生变化，须重新审查。Ready 不代表已提交 Blackboard或教师评分认可。
