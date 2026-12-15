国王翻边问题 · 三日调度与兑现局部修正
依赖 Python 3.10 或更高版本。请保留断言，不使用 -O。
study.tex 为文稿源文件，使用 XeLaTeX 编译两遍。下载的 PDF 已经编译完成。

一、只需标准库，不用下载两张十城大表
python strict_check.py failures1.tsv
核对 31 个根的起点、期限与标号，并遍历 triangle31.txt.gz 内全部策略树。完整检查一次翻边、不可碰罪犯、所有合法后继，以及判定日。检查器对修正局面还检查恰好一个出口、国王第一步确实封住它。
预期 PASS 31。状态 22742，合法走法 42463，需修正的残局 43。
python extend43.py failures1.tsv
为上述 43 个带历史的残局各加一个汇点，检查仅修正三天的规则在四天期限下能否成功。预期 extended_success 为 0。此项不表示从全图初始状态出发也失败。
python scheduling.py
逐批分配与执行的整数检查，含 307 组局部模式、21662 个带期限的图和 9274 组局部执行代表。
python entropy.py
对 4、5 点全体带标号图用两种递推复算。输出的是按已指定起点求值后再取最坏起点的统计。

二、可选的复算，需要 NumPy 和原始 data.zip 中 goal/10.keys、goal/10.vals
将数据包解压到本目录，另将附带的 failures1.tsv 复制到数据包的 goal 子目录下。如文件已存在，保留原版即可。此清单取自用户提供的 verification.zip。原始 10 城值表不在本包。
python costsame.py goal
重算 2600 个样本的共同排列与逐项最优费用。
python cash.py goal strict late3tri
利用原表给出的普通 A 下界审查原严格兑现和只宽限三天环的搜索。原严格规则应 0 个成功，后一种 31 个成功。late3tri 仅要求未翻过的三角形；另用 strict_check.py 核验所得策略确实只在有一个外部出口时使用修正。
python make31.py goal
重新生成当前目录中的 triangle31.txt.gz，建议在单独的复算副本里使用。所选分支可以不同，核对时以实际策略为准。生成器使用原表进行剪枝，独立检查器不使用原表。
本包提供 31 份可重放的成功证书。它没有独立生成全部 9733056 张图的数值，没有宣称已证明原题的一般取整上界。
