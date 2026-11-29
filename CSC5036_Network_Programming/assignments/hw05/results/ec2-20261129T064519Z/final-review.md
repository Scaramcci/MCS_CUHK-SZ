# EC2 运行后最终包复审

Reviewer: `/root/reviewer`，2026-11-29。未参与实现，也不是 `/root/verifier`。允许写入本记录及 notes/review.md；未改源码或 ZIP。

**Final readiness: Ready。** 无未解决 Critical/Major 问题。候选覆盖基础 100 分任务；可选 bonus 未提交，不声称获得加分。

实际文件：`submission/226040255_hw5.zip`，SHA-256 `bbcea1e9de8ef3e4bf0a918a08df0aecce84fcb1d563e5b1dc98c18d54fee18e`。

复审重新读取实际 ZIP，CRC 正常，恰好 15 个指定源码。11 个禁止改动文件仍逐字节等于原件；四个实现与初审版本不变。用 Python zipfile/hashlib 作断言，全部 15 个源码哈希与实机 evidence/run.json 和独立 r2 hashes.json 一致，无额外父目录、README、日志、二进制、缓存、测试补充或密钥。

已审阅 run.md、verification.md、evidence/run.json、environment.txt、build.txt 和三个教师客户端完整输出。环境为 t3.small、Ubuntu24.04.5 LTS、x86_64、Python3.12.3、gcc13.3.0/C17。构建无警告；main/test/benchmark 依次使用 127.0.0.1:5001，退出码均为0，逐项返回值正确且无失败标记。benchmark 完整覆盖三部分和1MB echo。服务最终-15为运行器测试完成后发送SIGTERM清理，未将其误判为运行故障。

运行由主会话执行，独立 Verifier 复核下载证据，本 Reviewer 审提交包与这些证据的对应关系；没有把作者的 SSH 执行写成本 Reviewer 亲自重跑。扩展边界和 sanitizer 在本机独立执行，指定 EC2 运行的是教师三个客户端。Learner Lab 归属根据用户提供的课程实例上下文确认。

初审的 EC2 环境缺口已关闭。未修改最终包，无须重新打包。Ready 表示受检版本准备就绪，不代表已上传 Blackboard或教师认可分数。
