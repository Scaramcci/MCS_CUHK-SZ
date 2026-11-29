# EC2 运行证据独立复核

Verifier: `/root/verifier`，2026-11-29。运行执行者为 `/root`；本次是对下载的实机证据、执行脚本和源码版本的独立复核，未由 Verifier 重新 SSH 运行。

结论：**该版本在指定 EC2 配置下的教师构建、演示、测试和 benchmark 运行证据通过复核。**

## 版本对应

独立用 Python `zipfile`、`hashlib` 核验提交包的全部 15 文件哈希，与 `evidence/run.json` 中实机源码哈希完全相同，并逐项等于先前独立本地验证 r2 的哈希。自动核对结果见 `verification-hashes.json`。

ZIP SHA-256：`bbcea1e9de8ef3e4bf0a918a08df0aecce84fcb1d563e5b1dc98c18d54fee18e`。

## 环境与执行

- `environment.txt`：Ubuntu 24.04.5 LTS、x86_64、DMI `t3.small`、gcc 13.3.0、GNU Make 4.3、系统 Python 3.12.3；满足教师指定 OS、架构、实例类型及语言工具链版本要求。
- `started-utc.txt`：2026-11-29 06:56:25 UTC，即北京时间 14:56:25。目录时间戳为运行标识，不作为实际开始时刻。
- `build.txt`：教师 Makefile 使用 `-std=c17 -Wall -Wextra` 完整构建，无告警。
- `run.json`：构建及三个客户端退出码均为 0；`tests/run_ec2.py` 的实际逻辑确认三个客户端逐个运行，使用系统 Python、`127.0.0.1:5001`。服务进程最终 `-15` 是 runner 在测试完成后的 `terminate()`，并非运行失败。

Learner Lab 账户归属依赖用户提供的课程实例上下文；OS/DMI 日志本身不证明 AWS 账户性质。

## 输出逐项核验

`main.py.txt` 的加法 15、greet、负数判断 False、字符串 echo、None、预期错误、数组和 14、Alice 对象及两条 greetings 均正确。

`test.py.txt` 的基本功能、五类参数场景、未知函数/错误类型/除零、断连再连接（12 和 30）、数组和 15、对象和三条 greeting 全部成功；没有失败标记或 traceback。

`benchmark.py.txt` 的三部分均完整结束，原脚本执行返回值检查。1 MB echo 行正常；add 实测约 16140 calls/s、1 KB echo 约 12851 calls/s。这些是该次实机测量，不用于声称 bonus 性能优势。

本次复核未发现待修复问题。先前 r2 扩展边界与 sanitizer 检查在本机执行，没有把它们标为 EC2 执行。最终包仍由独立 Reviewer 负责验收。
