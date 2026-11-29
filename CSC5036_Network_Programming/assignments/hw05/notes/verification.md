# hw05 独立技术验证

Verifier：`/root/verifier`，2026-11-29；未参与实现。输入为教师 `requirement/Assignment-5.md`、ZIP、`notes/plan.md` 与 `src/Assignment-5/`。本记录不是最终提交包审查。

## 当前结论

**r2 本地独立技术验证通过；教师指定 EC2 配置下的运行证据已独立复核通过。** 代码仅四个指定文件与原件不同；其他提供文件逐字节一致。最新完整源码哈希见 [r2 hashes.json](../results/verification-20261129-r2/hashes.json)。`rpc_server_stub.c` SHA-256 为 `78072b6f4d9d5e7dd60435132117eef6db92c199d70e79158ed247eddd42f11c`。

## Passed checks

- 隔离副本通过教师 Makefile 的 C17 编译，无编译告警。教师 `main.py`、`test.py`、`benchmark.py` 原样执行，退出码均为 0，输出均无 `❌`。逐项检查结果，未仅依赖脚本退出码。
- 九个远程函数；空数组；嵌套 JSON、中文和 emoji；1 MB echo；整数边界、溢出拒绝；除零和 INT32_MIN/-1 拒绝；参数个数与类型；编码失败后仍可正常调用。
- 无效/空/尾随垃圾请求；字节级分段帧；未知函数；截断请求断连后新连接正常调用。
- 假服务端的八种格式错误响应均触发 `ProtocolError`；对端关闭触发 `ConnectionError` 且清理连接状态。
- 注册重复、注册满、运行中注册、无效 server 检查。
- ASan/UBSan/LSan harness：九包装、800 次普通调用、2000 次 echo/错误请求生命周期、小发送缓冲的 1 MiB socketpair 完整传输、EOF 和失败发送；退出 0，无 sanitizer 诊断。r2 已重复执行。
- r2：`echo("a\x00b")` 返回执行错误，避免静默截断；正常字面量 `r"a\u0000b"` 原样返回。

## 修复记录

首轮发现 cJSON 不支持嵌入 NUL，`echo("a\x00b")` 错误返回 `"a"`，复现见 [nul.txt](../results/verification-20261129/nul.txt)。问题退回 `/root`，由作者修改请求预检，Verifier 未改实现。r2 对修复及原用例复验通过。嵌入 NUL 的字符串属于当前库不能执行的输入，明确返回错误，并不声称能保真回传该字符串。

## 命令和证据

工作目录：仓库根（harness 编译运行在各自验证目录）。

```bash
python3 CSC5036_Network_Programming/assignments/hw05/results/verification-20261129-r2/run.py
python3 CSC5036_Network_Programming/assignments/hw05/results/verification-20261129-r2/extra.py
```

`run.py` 从受检源目录复制隔离树，记录哈希和环境，运行 `make`，启动 `server 5001`，依次执行三个教师客户端，并在 finally 中结束自身启动的服务。完整日志在 [r2 验证目录](../results/verification-20261129-r2/)。第一轮日志保留于 [初次验证目录](../results/verification-20261129/)。

Sanitizer 编译命令（在 r2 目录）：

```bash
gcc -std=c17 -Wall -Wextra -g -fsanitize=address,undefined -fno-omit-frame-pointer -IAssignment-5/rpc_lib/c/include -o harness-all harness-all.c Assignment-5/server_app/functions.c Assignment-5/rpc_lib/c/src/rpc_connection.c Assignment-5/rpc_lib/c/src/rpc_server_stub.c Assignment-5/rpc_lib/c/src/cJSON.c -lpthread
./harness-all > sanitizer-all.txt 2>&1
```

## Warnings / 未执行项

- 本地扩展检查环境 Python 3.14.7、gcc 15.2.0、Linux x86_64。后续实机教师程序已由 `/root` 在 Ubuntu24.04.5/Python3.12.3/t3.small 上运行，本 Verifier 独立复核源码版本及完整输出，详见下方补充。
- 首次沙箱运行 socket 被拒绝，后经授权使用本地 socket 重试；保留 `sandbox-failure.txt`。harness 首次漏 include 参数编译失败，修正命令后通过，保留 `compile-attempts.txt`。
- 未注入 malloc 失败或 EINTR；EINTR 分支经过代码检查，不能声称经过信号注入测试。未证明所有可能输入或内存耗尽情况下正确性。
- 最终 ZIP 需独立 Reviewer 检查；此记录不代表已提交 Blackboard。

## EC2 后续复核

已复核 [实机证据](../results/ec2-20261129T064519Z/verification.md)。提交 ZIP 全部 15 文件、EC2 实际运行源码、r2 本地独立验证源码哈希一致；Ubuntu 24.04.5 LTS、x86_64、t3.small、gcc C17 和系统 Python 3.12.3 符合配置；教师 main/test/benchmark 全部输出正确且无失败标记。Verifier 独立检查下载证据，没有将作者执行的 SSH 运行表述为本人重新执行。

下一阶段：独立 Reviewer 审查相同版本最终包；无须修改代码。
