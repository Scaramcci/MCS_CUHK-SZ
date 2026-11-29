# CSC5010 AI Projects 1–4

四项实验已完成，本轮已补齐用户授权的姓名、学号，并依照学号抽取 take、saturday、win、man 四个 KNN 展示词。对应图表和分析已更新；训练、全量评价、SimLex及类比样例不变。个性化独立技术检查见 notes/verification-personalization.md；四个最终提交包独立审查均为 Ready，见 notes/review-personalization.md。尚未上传学校平台。

## 交付

`submission/Project1_CBOW.zip`、`Project2_SkipGram.zip`、`Project3_Transformer.zip`、`Project4_BERT.zip`；各 ZIP 有 PDF、可编辑 HTML、图片、代码、真实输出和运行说明。展开目录保存相同文件，SHA-256 清单用于核验。Word2Vec 包含生成的词向量；Transformer/BERT 权重保留在本机 checkpoints/，教师未要求上传这些权重。

## 已运行结果

| 项目 | 结果 |
|---|---|
| CBOW | 10 epochs；SimLex Spearman 0.093407；类比 42/8591 |
| Skip-Gram | 10 epochs；SimLex Spearman 0.106589；完整评价见 results/skipgram-20261129/evaluation.json |
| SGNS | 10 epochs；SimLex Spearman 0.101333；完整评价见 results/sgns-20261129/evaluation.json |
| Transformer A/B | 各6 epochs；测试准确率 90.48% / 88.04% |
| BERT MRPC | 2 epochs；验证 accuracy 70.34%，F1 0.818045 |
| BERT SST-2 | 2 epochs；验证 accuracy 84.17%，F1 0.847682 |

新闻原始划分有重复。保留测试集、按清洗标题去重后的 train/dev/test 为 44873/2499/2500。测试集只含财经500、教育1000、娱乐1000例。Word2Vec 指定 realm 不在 Reuters 中，KNN 标明 OOV，均值分母49；SimLex覆盖680/999，类比覆盖8591/19544。报告完整披露这些范围。

## 运行

工作目录为本目录，Python 3.10；实际训练使用本机 `NLP` conda 环境、RTX 4090 Laptop。沙箱内可能看不到 GPU。`requirements-runtime.txt` 记录主要运行依赖，`results/environment-*.json` 分别记录基础与 BERT overlay 环境。没有更改系统环境；BERT额外依赖在 local_artifacts/python-deps。

```bash
python -m pip install -r requirements-runtime.txt
python -c "import nltk; [nltk.download(x, download_dir='data/nltk') for x in ['reuters','punkt','punkt_tab']]"
python src/run_word2vec.py cbow --run-id cbow-new
python src/evaluate_word2vec.py cbow --run-id cbow-new
python src/run_word2vec.py skipgram --run-id skipgram-new
python src/evaluate_word2vec.py skipgram --run-id skipgram-new
python src/run_word2vec.py sgns --run-id sgns-new
python src/evaluate_word2vec.py sgns --run-id sgns-new
python src/run_transformer.py --task A --run-id transformer-A-new
python src/run_transformer.py --task B --run-id transformer-B-new
python src/run_bert.py mrpc --run-id bert-mrpc-new
python src/run_bert.py sst2 --run-id bert-sst2-new
```

每次新运行必须使用新 run-id；脚本拒绝覆盖训练目录。若官方 Hugging Face 连接不可达，可设置 `HF_ENDPOINT=https://hf-mirror.com`；成功的本次 BERT 实验使用该镜像。官方直连失败日志保留在 results/bert-mrpc-20261129*，不作为成功结果。

学号仅影响四个 KNN 展示样本，训练与 SimLex/类比展示继续使用 seed 42。个性化结果保存为各运行目录的 evaluation-personalized.json；提交副本将其命名为 evaluation.json。姓名与学号从本机忽略目录中的生成配置读取，不硬编码在程序里。

## 来源与本地数据

- 教师原件 requirements/ 保留。Project1or2.rar 与 TransformerALL.zip 含数据，因此取消 Git 跟踪，完整原包仍在原位置，另有哈希一致备份 data/original_archives/。
- RAR 内容解压在 data/originals/Project1or2/；Reuters 在 data/nltk/；新闻在 data/THUCNews/data/；BERT模型和GLUE缓存在 data/huggingface/；完整句子预测/错分记录在 data/predictions/；全量词评价记录在 data/evaluations/。
- 教师指定上游 https://github.com/HIT-SCIR/plm-nlp-code ，原始源副本在 data/plm-nlp-code/，运行副本在 src/word2vec/，保留 LICENSE。没有课程内 Git 仓库或 submodule。
- 数据和模型不上传 Git。输入版本/哈希见 results/input-manifest.json；每次 run.json 有运行参数、硬件和源码哈希；部分 GPU 浮点结果跨环境可能略异。
- 未独立重训全部模型。Verifier 在新 venv（复用本机依赖，非全依赖重装）重载模型、复核完整分类预测及词向量指标；范围详见 notes/verification.md。

## 报告与构建

report/ 保留英文 HTML/PDF 及图表。src/build_reports.py 从结果生成报告；src/capture_reports.cjs 用独立无头 Chromium 截取真实 stdout 页面并打印 PDF。截图明确是已保存输出的浏览器视图，不冒充原始交互终端。教师材料未指定报告语言、页数或最终命名。生成程序与通用说明可跟踪；署名交付物、学号样本记录和数据仅保留本机。

按 notes/plan.md 执行；/root 为实现和报告作者，/root/technical_verifier 为独立技术验证，/root/requirements_reviewer 为独立要求与最终包审查。所有实测结果均来自实际运行。此前留空版本完整归档在 results/submission-history/before-personalization/。
