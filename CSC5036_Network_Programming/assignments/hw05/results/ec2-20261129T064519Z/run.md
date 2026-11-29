# EC2 实机运行

Executor: /root，2026-11-29。课程实例来自用户提供的 AWS Academy Learner Lab 上下文，截图及远端 DMI 均为 t3.small。远端记录确认 Ubuntu24.04.5 LTS、x86_64、系统Python3.12.3、gcc13.3.0、GNU Make4.3。

SSH初次环境检查成功后发现无gcc/make，执行 `sudo apt-get update -qq` 和 `sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq build-essential unzip zip`，退出0。

实际运行目录：`/home/ubuntu/hw05-runs/ec2-20261129T064519Z`。目录名在准备传输时生成；真实测试启动时间见 started-utc.txt。上传原样 submission/226040255_hw5.zip 与 tests/run_ec2.py（运行器位于源码树外，不入提交ZIP）。远端 `sha256sum -c` 确认ZIP为 `bbcea1e9de8ef3e4bf0a918a08df0aecce84fcb1d563e5b1dc98c18d54fee18e`，输出 `226040255_hw5.zip: OK`。

执行：

```bash
python3 -m zipfile -e 226040255_hw5.zip .
date -u > started-utc.txt
python3 run_ec2.py Assignment-5 evidence
```

运行器执行原Makefile的clean/build，启动C服务 `./server 5001`，顺序执行教师原样main.py、test.py、benchmark.py，均使用 `/usr/bin/python3` 和 `127.0.0.1 5001`。命令、源码SHA256和退出状态见 evidence/run.json；每个程序完整输出分别保存。测试结束后运行器向自己启动的服务发送SIGTERM，server_exit=-15是主动清理，不是测试崩溃。外层SSH退出0。

通过同一SSH连接下载 `evidence/` 和 `started-utc.txt`，未改写日志。主会话检查无失败标记且返回值符合样例；独立结论由Verifier填写。源码和最终ZIP全程未改。未运行可选bonus。

## 连接排障

本机到EC2的默认路由被Meta TUN接管，HTTPS出口查询与SSH路径不能保证一致。先前基于HTTPS查询结果逐个增加来源IP的方法不足以可靠定位SSH出口。只读路由检查显示：绑定物理Wi-Fi源地址后，路由改走真实Wi-Fi网关；实际 `ssh -b <Wi-Fi IPv4>` 连接成功，后续启用 ControlMaster/ControlPersist 同连接完成上传、运行、下载。未修改系统路由或代理配置，未放开全网SSH。地址和密钥保留在本机使用，不放入提交包。

后续同类环境可用 `ip -4 -brief address show wlp6s0` 查当前Wi-Fi地址，再以 `ssh -b <当前Wi-Fi IPv4>` 连接；Wi-Fi地址随网络可能改变。必要时可在代理客户端为该EC2目的地址配置DIRECT规则。不要用HTTPS查询结果直接断言SSH实际出口。
