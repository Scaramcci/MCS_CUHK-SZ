# 实现记录

Implementer: /root。授权范围为 hw05；使用 master，保留 hw04 已有修改与其他并行任务文件。

已完成四个指定源文件：Python 完整帧与异常转换；C 完整收发/EINTR/MSG_NOSIGNAL；服务器注册、派发和串行 accept；九个包装函数及 int32 溢出防护。echo 使用深复制，响应树释放后不影响请求所有权。连接用栈对象，避免教师 connection_destroy 不释放堆对象造成泄漏。教师 helper 与禁止改动文件保持原样。

已实际执行 `make -C src/Assignment-5/server_app`，退出 0，C17/Wall/Wextra 无警告。独立 Verifier 的运行证据和源文件哈希单独记录于 notes/verification.md 和 results/verification-*。

教师要求的 AWS Academy Learner Lab t3.small 运行尚未执行，已请求用户提供连接信息。本地测试不是指定实机环境。可选 bonus 不纳入此次基础实现包；没有性能加分主张。提交包按 15 个源码白名单生成，tests/pack.py 比对其余 11 个文件与教师原 ZIP 完全一致，并保存包与内部文件 SHA256。

下一角色：独立 Verifier 检查实现，再组装候选，由不同独立 Reviewer 审实际包。

## 独立验证反馈修复

Verifier 发现 cJSON 将 `a\u0000b` 静默截为 `a`。现于解析前识别未转义的 `\u0000` 并返回执行错误；普通字面量反斜杠不拒绝。该输入不能由配套 cJSON 字符串表示，不返回伪造的成功值。首次编辑 C 转义字符产生编译语法错误（make 退出 2），立即修正后重新 make 退出 0、无警告。最新 rpc_server_stub.c SHA256：`78072b6f4d9d5e7dd60435132117eef6db92c199d70e79158ed247eddd42f11c`，已交 Verifier 复验。

## 实机执行完成

2026-11-29 已在用户课程 t3.small / Ubuntu24.04.5 / Python3.12.3 / gcc13.3.0 运行同一提交ZIP的教师main/test/benchmark，退出0，原始输出已取回。见 results/ec2-20261129T064519Z/run.md 与 evidence/。源码未改，待独立Verifier核对证据及Reviewer更新结论。
