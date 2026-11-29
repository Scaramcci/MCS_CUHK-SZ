# EC2 连接状态

Executor: /root，2026-11-29。用户提供新实例截图，显示 Running、t3.small，授权沿用 hw04 本地密钥连接完成实机验证。

尚未登录，未上传或运行代码。候选 ZIP SHA256 仍为 bbcea1e9de8ef3e4bf0a918a08df0aecce84fcb1d563e5b1dc98c18d54fee18e。

实际连接尝试：默认 ssh 配置报 /etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf 权限错误；使用 -F /dev/null 跳过本机配置后，沙箱禁止 socket。经执行权限审核后两次直连 SSH，ConnectTimeout 分别为12秒和15秒，均退出255，Connection timed out。尚未到达身份验证阶段。使用 curl --noproxy '*' 查询直连出口 IP，供用户核对安全组 /32 来源；地址只在聊天展示，不写入仓库。

下一步：用户确认实例状态检查及 TCP22 安全组来源为当前电脑直连出口，再重试。不能据此判断密钥是否匹配，也不能标记实机验证完成。

用户修改安全组后再次连接，15秒超时（退出255）。连续四次通过直连 HTTPS 查询出口，观察到三个不同公网源地址，证实当前网络出口会轮换；具体地址只在聊天中用于用户配置，不写入仓库。需保留多个精确 /32 SSH 来源或使用稳定出口，然后复试。尚无远端登录或代码执行。

三条来源规则保存后，SSH 曾成功登录：Ubuntu 24.04.5 LTS / x86_64 / t3.small / Python3.12.3。发现无 gcc/make，随后实际执行 sudo apt-get update -qq 与 sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq build-essential unzip zip，退出0，安装完成。

之后上传连接反复在 banner exchange 期间超时或关闭，未得到远端上传/测试成功输出。再进行12次出口查询，得到与先前地址池完全不同的一个新公网地址；具体地址只在聊天展示。已请求用户增加此精确 /32 来源。不能把工具安装成功当成作业运行成功。
