# hw05 实施计划

Planner / Executor: /root，2026-11-29。目标：hw05，master；hw04 已有改动保持不动。

原件是 requirement/Assignment-5.md 和同目录 ZIP（本作业实际目录为 requirement，不改名）；原先没有作业 README 或下级 AGENTS.md。ZIP 内 README 与独立要求核对。沿用 hw04 学号 226040255。

| 来源章节 | 实现/交付 | 验收 |
|---|---|---|
| Protocol / Part 1 | rpc_connection.c，4 字节大端帧、完整 I/O | 分段、EOF、断连、EINTR 检查 |
| Part 2 | rpc_server_stub.c，注册/派发/串行连接 | 无效请求、未知函数、持续连接和重连 |
| Part 3 | rpc_client_stub.py | 五类异常、帧与状态格式 |
| Part 4 | server_app/main.c 九个包装 | 教师测试及类型/空数组/整数边界 |
| Required Experimental Environment | Learner Lab t3.small Ubuntu24.04 Python3.12 C17 | 实机连接待用户提供；本地检查不替代实机 |
| Submission Guidelines | 226040255_hw5.zip，Assignment-5/ 下15个指定文件 | 解包编译、原件比对、清单和 SHA256 |
| Bonus | 可选独立 bonus 树 | 只有正确性通过且 benchmark 明显改善时保留 |

截止 2026-11-29 23:59 UTC+8。仅允许标准 C/POSIX/cJSON/Python 标准库，无报告。禁止修改教师 headers、cJSON、functions、Makefile、exceptions、clients。

代码调研：Python 客户端全部方法为空；C 库 TODO 全空；functions.c 的 add/sum/divide 使用 int32，包装先检查溢出；echo 必须复制或转移所有权；provided connection_destroy 只关闭不释放，handle_client 用栈连接避免泄漏。注册名使用调用者生命周期（应用传字符串常量），保留教师 destroy 原样。cJSON 官方说明 https://github.com/DaveGamble/cJSON 的 Working with the data structure、Parsing JSON、Printing JSON、Caveats 已查阅；添加子项转移所有权，打印缓冲须释放，cJSON 不支持嵌入 NUL 的字符串。

顺序：Python → 连接库/服务器 → 包装 → make 与教师 main/test/benchmark → 补充边界与 sanitizer → 独立 Verifier → 组装 → 不同独立 Reviewer。

实现策略：先完整编码请求再发送；中断重试，零字节视 EOF；响应 status/字段严格验证；请求以带终止符缓冲解析并拒绝尾随垃圾；错误信息固定 Function not found / Execution error；每轮释放请求、结果和响应。包装按数量/类型检查，转换之前检查 int32 范围，调用实现前检查运算范围。

自动检查命令：make -C src/Assignment-5/server_app；在 server 5001 运行时依次 python3 client_app/main.py/test.py/benchmark.py 127.0.0.1 5001（分别执行）。读取所有失败标记，不能只看退出码。补充测试保留在 tests/，不入包。

实机检查依赖连接信息；代码与本地检查继续。无须用户逐阶段批准（用户已授权完成和打包）。不上传 Blackboard、不启动付费实例、不改 Git 历史。
