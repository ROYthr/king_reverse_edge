# ROYthr 的研究索引

每行给出成稿和可编辑的证明源码。复核程序与对应的 TeX 文件放在同一主题目录中。四个[压缩包](outputs/)保留了各阶段发布时的文件组合。

| 主题 | 报告 | 证明源码 |
| --- | --- | --- |
| 问题与两种规则 | [证明与核验](outputs/国王翻边问题-证明与核验.pdf) | [king-proof.tex](work/king_compare/king-proof.tex) |
| 第二问 | [分轮与前缀计数](outputs/国王翻边第二问-分轮与前缀计数.pdf) | [part2.tex](work/king_compare/part2.tex) |
| 第二问 | [逆边匹配与近最优图](outputs/国王翻边第二问-逆边匹配与近最优图.pdf) | [further.tex](work/volumes/further.tex) |
| 路线二和三 | [兑现余量与多星心调度](outputs/国王翻边-兑现余量与多星心调度.pdf) | [report.tex](work/route23/report.tex) |
| 策略证书 | [三日调度与兑现修正](outputs/国王翻边-三日调度与兑现修正.pdf) | [study.tex](work/game_compare/study.tex) |
| 路线三 | [多中心图与前缀条件](outputs/路线三-多中心图与前缀条件.pdf) | [route3-proof.tex](work/route23/route3-proof.tex) |
| 共同排列 | [静态差距与对局预算](work/common_order/joint_order.pdf) | [joint_order.tex](work/common_order/joint_order.tex) |

## 复核与数据

- [快速复核](../../README.md#快速复核)覆盖策略证书和共同排列。更多检查见[证书包说明](work/game_compare/README.txt)。
- 在仓库根目录运行 `node members/ROYthr/work/king_compare/verify.cjs 5`，可以和 [results.jsonl](work/king_compare/results.jsonl) 的五城记录对照。预期为 12 个同构类，最大差值为 1。
- [十城分析脚本](work/king_new/)依赖原始数据包。完整复算需要将值表放在 `work/king_new/goal/`，证明流放在 `work/king_new/cert/`。运行这些脚本前先进入 `work/king_new/`，其中 `analysis10.py` 还需要 NumPy。大型数据和外部参考资料保存在本地。
- 编译成稿时进入对应源码目录，用 XeLaTeX 连续编译两遍。例如在 `work/common_order/` 中连续运行两次 `xelatex joint_order.tex`。
