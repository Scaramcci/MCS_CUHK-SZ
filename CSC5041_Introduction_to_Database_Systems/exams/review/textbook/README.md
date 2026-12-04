# 数据库系统导论：从零学习教材

新版独立于上一层旧版，包含14章正文、术语附录及HW2缓存轨迹。`main.tex`为入口，`chapters/`为分章源文件，`preamble.tex`和`assets/`随源码一同保留。

## 编译

在本目录执行 `python3 build.py`。需要MacTeX/TeX Live、XeLaTeX、latexmk，以及Songti SC、Hiragino Sans GB、Menlo字体；跨平台可在preamble.tex替换为本机中文/等宽字体。脚本在临时目录编译，完成后输出`数据库系统导论_从零学习教材.pdf`，诊断保存在`notes/build.log`。

## 内容与核验

- 来源/知识点映射：`notes/coverage.md`；阶段记录：`notes/progress.md`。
- 独立读者审查：`notes/baseline-review.md`、`notes/rewrite-review.md`；独立理论计算验证：`notes/verification.md`和`results/verification/`。
- `python3 tests/check_sql.py`仅在隔离SQLite内执行可移植SELECT语义检查，不等于PostgreSQL运行验证。PL/pgSQL、PostgreSQL专属DDL/触发器示例经静态审查，当前没有本地PostgreSQL运行记录。
- 13份PPT、Tutorial1–3、HW01/02为已获得主要来源；没有Tutorial4–6原题和后续Trans2课件。按教学计划补充的内容已标明。
- 旧版PDF/TeX及原始教师文件保留。独立中文题册、答案册和独立术语册仍位于上一层，本次修改范围为讲义重写。
