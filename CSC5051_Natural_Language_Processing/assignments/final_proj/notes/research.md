# Verified background and template sources

Researcher / executor: root. Accessed 2026-11-29. These references describe prior work, not results from this project.

- Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models*, arXiv:2106.09685, 2021. https://arxiv.org/abs/2106.09685 . Supports frozen-base low-rank update formulation. We do not reuse its empirical performance numbers as our own.
- Dettmers et al., *QLoRA: Efficient Finetuning of Quantized LLMs*, arXiv:2305.14314, 2023. https://arxiv.org/abs/2305.14314 . Supports frozen 4-bit backpropagation, NF4 and double quantization. Our common optimizer is AdamW, not the paper's paged optimizer.
- Houlsby et al., *Parameter-Efficient Transfer Learning for NLP*, ICML/PMLR 97, pp. 2790–2799, 2019. https://proceedings.mlr.press/v97/houlsby19a.html . Supports the bottleneck-adapter family; our single post-FFN insertion differs from its two-insertion design.
- Zhang et al., *AdaLoRA: Adaptive Budget Allocation for Parameter-Efficient Fine-Tuning*, arXiv:2303.10512, ICLR 2023. https://arxiv.org/abs/2303.10512 . Adaptive importance-based allocation motivates comparison with static allocations. AdaLoRA itself is not an implemented baseline in this project.
- Socher et al., *Recursive Deep Models for Semantic Compositionality Over a Sentiment Treebank*, EMNLP 2013, pp. 1631–1642. https://aclanthology.org/D13-1170/ . Dataset origin.
- https://huggingface.co/Qwen/Qwen2.5-1.5B : actual model card, Apache-2.0. Use pinned revision from configs/experiment.json, not an unversioned future model.
- https://huggingface.co/datasets/stanfordnlp/sst2 : dataset card marks license unknown. Use retrieval code; do not assert an unsupported permissive data license.
- https://docs.adapterhub.ml/methods.html : SeqBnConfig inserts an adapter after FFN; DoubleSeqBnConfig inserts after attention and FFN. Runtime version is pinned to adapters 1.3.0; actual active state, trainable parameters and gradients were checked in the installed implementation.

## Course templates

- Report: https://www.overleaf.com/read/nkgjmyqghssh . Downloaded source zip in requirement/NLP_Final_Project_Template.zip. Working report uses its neurips_2024.sty unchanged; report.tex overrides the conference footer with the actual course/project label and uses final mode to display author blanks.
- Poster: https://docs.google.com/presentation/d/1pBJuB-wazGyGHTiDNQ6msihS2cyyZDYL71VgE6o3FrE/edit . Original PPTX and PDF preserved in requirement/Poster_LLM.*. One portrait A2 page (1190×1683 PDF points). It uses a university logo, purple header/footer, gold section bars and two body columns, with a note allowing customized blocks. The sample retains a CSC6203 LLM label; the working poster uses the current CSC5051 course label. The local LaTeX poster reproduces this structure and original extracted logo, with content-specific block positions. It is a new editable LaTeX source and PDF, not an edited Google Slides document. No cloud document was modified.

## Evidence boundaries

Two seeds provide an initial variation estimate, not a strong significance claim. Exact normalized duplicate removal does not identify SST sentence families. Shared GPU timing is observed execution cost rather than an isolated hardware benchmark. Neither public benchmark contamination nor pretrained-data provenance is audited here.
