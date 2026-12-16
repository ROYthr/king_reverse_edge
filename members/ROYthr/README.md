# ROYthr 的研究索引

## 方向二阶段性总报告 v2 · 统一底座版

[阅读总报告 v2（PDF）](outputs/king-direction2-report-v2.pdf) · [两页变更摘要](outputs/king-direction2-v2-changes.pdf) · [在线阅读摘要](outputs/king-direction2-v2-changes.md) · [统一验证索引](outputs/king-direction2-v2-verification.md) · [下载完整源包](outputs/king-direction2-v2-source.zip)

本次校订沿用正文右下角的页码。第 90 页 III.6「固定目标的费用」统一使用 $\phi_3$。第 127 页 IV.17 后补入七城源点真锁例，说明最高出度档无真锁需要 $P\ne\varnothing$。该例只涉及指定首翻，图级仍有 $s_B(F)=S(F)=7$。

- [正文源码](work/direction2-v2/manuscript/)可用 XeLaTeX 连续编译三遍 `report.tex`。完整源包另含 Markdown、生成程序、历史原件及复核说明。
- 进入[七城例验证目录](work/direction2-v2/b1/)，依次运行 `python verify_asym6.py` 和 `python verify_source.py`。两项仅需 Python 标准库。七个起点的严格策略树共 173 个节点，末行应含 `PASS D=7 source=7 first=2>1 next=3 forced=1>2`。

## 方向二阶段性总报告 v1 · 2026-12-16

[阅读总报告（PDF）](outputs/king-direction2-report.pdf) · [复核索引](outputs/king-direction2-verification.md) · [下载源包与历史原件](outputs/king-direction2-source.zip) · [下载六份原始证据包（合计约 282 MB）](https://github.com/ROYthr/king_reverse_edge/releases/download/roythr-direction2-2026-12-16/king-direction2-evidence.zip)

目前已得 $\lfloor(n-1)/3\rfloor\le\Delta(n)\le 59n/168+O(\sqrt n)$。当 $n=3k\ge48$ 且 $t_A=2k+1$ 时，I.13 给出 $t_B\le n$。一般图的精确公式与渐近等式仍待证明。

报告第 2 页可跳转到 48 条编号结论。第 88–111 页讨论锁边补偿，第 112–114 页区分手证和计算证据，第 115–120 页列出下一步问题。页码均以正文右下角为准。

- **编辑正文**　进入[正文源码目录](work/direction2/manuscript/)，用 XeLaTeX 连续编译三遍 `report.tex`。源包另附 12 份历史原件及引用位置。
- **检查数据**　可直接查看 [31 张图的对照表](work/direction2/verification/roots.csv)、[重放记录](work/direction2/verification/run.txt)和[六包校验值](work/direction2/verification/originals.sha256)。大文件按需下载，阅读和编译无需证据包。
- **重放证书**　将源包和证据包解压到同一空目录，保留 `archives/` 内六个 ZIP。进入解压出的 `verification/` 目录，用 Python 3.10 或更高版本运行 `python audit.py ../archives --replay`。程序会重写该目录的 `roots.csv`。应看到 11 个 `>>>` 标记和 `ALL REQUESTED CHECKS PASSED`。这一步只重放已有检查，未覆盖从头枚举和全部 C++ 下界。

## 方向二阶段性总报告 · 38 页整理稿

[阅读整理稿](outputs/国王翻边问题-方向二阶段性总报告.pdf) · [单文件 LaTeX 源稿](outputs/国王翻边问题-方向二阶段性总报告.tex) · [32 项验证索引](outputs/国王翻边问题-统一验证索引.csv) · [31 例对照表](outputs/国王翻边问题-31例对照.csv) · [完整复核资料包（54.7 MiB）](outputs/国王翻边问题-阶段报告与复核资料.zip)

这份独立整理稿按四个模块汇总研究进展。第 2–4 页列出定理依赖和符号，第 27–31 页对照十城样本，第 34–38 页列出待证问题。引用时请注明版本和页码。

**一般上界的证据范围**　[v2 变更摘要](outputs/king-direction2-v2-changes.md)沿用 $59n/168+O(\sqrt n)$。整理稿中的 $20n/57+O(\sqrt n)$ 来自阶段记录，仍待正式复核，详见验证索引 G0。

解压资料包后，在包的根目录依次运行 `python -B check_files.py` 和 `python -B audit/reconcile.py`，可检查 104 个文件的校验值及 31 例的表间关系。验证索引中的路径均相对于解压目录。其余复核步骤见包内 `README.md`。

## 各阶段报告

每行给出成稿和可编辑的证明源码。复核程序与对应的 TeX 文件放在同一主题目录中。[压缩包](outputs/)保留了各阶段发布时的文件组合。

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
- [十城分析脚本](work/king_new/)使用上方证据包中的两份原包。将 `king-gap-supplement-data.zip` 的 `goal/` 和 `king-gap-supplement-verification.zip` 的 `cert/` 放在 `work/king_new/` 下。运行这些脚本前先进入 `work/king_new/`，其中 `analysis10.py` 还需要 NumPy。
- 编译成稿时进入对应源码目录，用 XeLaTeX 连续编译两遍。例如在 `work/common_order/` 中连续运行两次 `xelatex joint_order.tex`。
