# DDA5001 Final Project · Part III

手册第 1 页截止 Dec 27 23:59，未注明时区。目录原有手册，无单独 requirements、作业 README 或下级规则。课程 [p3 源码](https://github.com/CUHKSZ-Course/DDA5001-26Fall/tree/bae2ff66ce2cf0973bf79264777222d6c7c37df6/p3) 原件保存在 local_artifacts/upstream，工作副本 src 仅修改 exercises.py 的两个函数。输入及工作副本 SHA-256 见 results/inputs.sha256。

## 执行与验收

- Codex 规划及实施。手册 pp.4–5 按 src/deploy/README.md 准备数据和固定版本环境，调用 deploy/run_classroom.sh，检查 128 组各 4 条训练记录、两臂各 590 × 8 条、题目和种子匹配。保留教师指定的 original 及五次采样摘要。
- p.5 在 src 内运行 python3 check_analysis.py，修改前后记录见 results/before.txt 和 after.txt。下载官方导出后在解压目录替换 exercises.py，重跑检查和 python3 analyze.py run > analysis.json。
- pp.6–7 以实际轨迹解释训练信号、配对变化、成本与局限。核对两页英文正文、组员贡献、顶层文件、run/ 完整性和权重排除。独立技术验证和候选审查分别交给未参与创作的人员。未经补填及复审不提交。

## 实验环境

运行目录 dda5001-p3-20261217，RTX A6000 48 GB。复用 Part II 的 Qwen3-4B-Instruct-2507（cdbee75f17c01a7cc42f958dc650907174af0554），逐文件核对已有校验值。驱动 570，项目内解压 NVIDIA cuda-compat-13-0 580.196.11，未更改系统驱动。Python 3.12.16。服务器未提供 Git，首次 uv sync 失败，改用 uv.lock 所列提交的源码 ZIP 安装 mbridge 及 TransferQueue，其他依赖沿用冻结文件及教师校验值。数据来源为 src/data/panel-128.zip 和 src/reference 下两个官方 ZIP，仅本地及授权服务器保存。

## 12 月 17 日训练与评测

训练已完成 128 步，耗时 9,731 秒。按要求暂缓评测时，预建的空目录使 evaluate.py 在加载模型前退出，原流水线的 FileExistsError 对应此次暂停。恢复前核实两处目录为空，移除空目录后单独执行 setup/resume-eval.sh。先用最终 adapter 评测并导出官方包，再用同一张卡补测 original-local。基准配对分析仍使用教师指定的 original。两轮均使用 96 并发上限、CUDA Graphs、8 次采样和 4,096 token 上限。进度见服务器 setup/eval.log，结束状态见 setup/eval.exit。不要重新运行训练。

## 12 月 18 日结果与交付

两轮评测在北京时间 01:33:52 结束，setup/eval.exit 为 0。local_artifacts/eval/ 保留原始导出 ZIP、补测响应和计时、日志及退出码，ZIP 和补测两文件已核对远端 SHA-256。训练记录在 local_artifacts/trained/，权重在 checkpoints/lora_adapter/。原始备份及权重校验通过。配对基线为教师提供的 seed 42，补测仅用于 A6000 计时，补测生成记录与官方基线不同。

Codex 用完成的 exercises.py 替换解压副本中的同名文件，运行以下命令，均成功。分析结果另存 results/analysis.json，独立技术验证见 notes/verification.md。

```sh
cd local_artifacts/work
python3 -B check_analysis.py
python3 -B analyze.py run | cmp - analysis.json
python3 -B inspect_trajectory.py run training 30
python3 -B inspect_trajectory.py run training 16
python3 -B inspect_trajectory.py run eval math500 test/algebra/2159.json --draw 2
```

Codex 编写 report/report.tex，正文指标取自 analysis.json。补测时间为 a6000-original.json 中 seconds_by_draw 的八批之和，AIME 合并三个年份。训练时间摊平点按相同题量及批处理吞吐计算。组员和贡献须据实补填。报告在 report/ 下使用 pdflatex -halt-on-error report.tex 编译。候选 local_artifacts/candidate/part3-analysis.zip 保留 run/，仅对日志副本中的账户路径与主机信息脱敏，另附 a6000-original.json。补填后需更新 ZIP 根目录的 report.pdf 并复核。未上传。
