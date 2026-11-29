# hw05 — JSON RPC Library

教师原件：[Assignment-5.md](requirement/Assignment-5.md)、[原始代码包](requirement/Assignment-5.zip)。截止 2026-11-29 23:59（UTC+8）。原文课程号 CSC4303，沿用 CSC5036 课程目录。

## 当前状态

**Ready**：最终 ZIP 已通过[独立最终审查](results/ec2-20261129T064519Z/final-review.md)，可由用户提交 Blackboard。

四个指定文件已实现，本地独立验证通过：原 Makefile 编译、教师 main/test/benchmark、补充分段/错误/边界测试及 sanitizer 检查均通过。已在用户课程 Learner Lab 的 t3.small 实机运行教师 main/test/benchmark，并通过独立证据复核；独立 Reviewer 已核对实际包并判定 Ready。

代码在 [src/Assignment-5](src/Assignment-5/)。只修改 `rpc_lib/c/src/rpc_connection.c`、`rpc_lib/c/src/rpc_server_stub.c`、`rpc_lib/python/rpc_client_stub.py`、`server_app/main.c`。其余提供文件按字节保留。使用 C17/POSIX、配套 cJSON 和 Python 标准库，无额外依赖。

## 运行

教师要求 Ubuntu Server 24.04 LTS x86_64、t3.small、系统 Python 3.12、gcc/make，服务器和客户端在同一实例。由作业目录进入：

```bash
cd src/Assignment-5/server_app
make
./server 5001
```

第二终端进入 `src/Assignment-5`，依次执行并逐项检查输出：

```bash
python3 client_app/main.py 127.0.0.1 5001
python3 client_app/test.py 127.0.0.1 5001
python3 client_app/benchmark.py 127.0.0.1 5001
```

测试会捕获部分错误，退出码为 0 不代表所有项通过。2026-11-29 已完成实机运行，环境为 Ubuntu24.04.5 x86_64、Python3.12.3、gcc13.3.0、t3.small。无须开放 5001 入站安全组。

## 提交与记录

已生成 [226040255_hw5.zip](submission/226040255_hw5.zip)，沿用此前作业学号。只放 `Assignment-5/` 下教师指定的 15 个源码文件，不含 README、报告、运行结果、测试补充、缓存或二进制。可选性能 bonus 本次未纳入。

`python3 tests/pack.py` 从工作源码生成 ZIP，并逐字节比对 11 个禁止修改的原文件。旧 ZIP 自动存入 results/submission-history，清单及 SHA256 存入 results/package-*.json。生成之后须重新独立审查，不能沿用旧结论。

- [实施计划及要求映射](notes/plan.md)
- [实现记录](notes/implementation.md)
- [独立技术验证](notes/verification.md)
- [最终包审查](notes/review.md)
- [实机运行记录](results/ec2-20261129T064519Z/run.md)与[独立证据复核](results/ec2-20261129T064519Z/verification.md)

原件无需输入数据集；网络检查使用临时合成参数。包仅在本机保存，未上传 Blackboard 或 GitHub。作业原件、内部证据和最终包分别保留。
