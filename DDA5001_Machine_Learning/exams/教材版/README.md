# 中文机器学习教材版

主文件：DDA5001_中文复习讲义_教材版.tex。保留 chapters/ 和 figures/ 与它同级；全部图形为可编辑 TikZ，无外部图片依赖。

在本目录使用 XeLaTeX（需 ctex、Fandol、TikZ、amsmath 等 TeX Live 标准组件）编译两次：

```sh
xelatex -interaction=nonstopmode -halt-on-error DDA5001_中文复习讲义_教材版.tex
xelatex -interaction=nonstopmode -halt-on-error DDA5001_中文复习讲义_教材版.tex
```

本版覆盖第1–22讲、Tutorial及Homework相关概念，按知识依赖重排。旧讲义及独立中英术语表位于上级 exams/，未修改。
课程来源、独立阅读审查和数值核验记录位于 notes/。例题及教学图不代表课程实测实验；本次未重新运行课程训练项目。
