# 国王翻边问题

研究竞赛图上的追逃博弈，比较允许重复翻边和每条边至多翻一次两种规则下，国王保证围困罪犯所需的天数。各篇报告记录不同阶段的推导，具体结论以文中的假设和适用范围为准。

## 从这里开始

| 目录 | 用途 |
| --- | --- |
| [ROYthr](members/ROYthr/) | 已有报告、证明源码和复核程序，按研究主题索引 |
| [teammate](members/teammate/) | 第二位成员独立维护的推导、程序和成稿 |
| [shared](shared/) | 双方确认过的定义、数据说明和联合成果 |

## 两人协作

两人各自克隆仓库。开始一项工作前，先同步 `main`，然后用自己的目录名作为分支前缀。例如，第二位成员可以这样开始第一份笔记。

```bash
git clone https://github.com/ROYthr/king_reverse_edge.git
cd king_reverse_edge
git switch -c teammate/first-note
```

将笔记保存到 `members/teammate/work/` 后，检查改动再提交。

```bash
git add -- members/teammate/
git diff --cached --stat
git commit -m "补充第一份研究笔记"
git push -u origin HEAD
```

ROYthr 使用 `ROYthr/<主题>` 分支和 `members/ROYthr/`。向 `main` 提交合并请求时，写明改动、复核方法和仍未证明的部分。修改共享内容或对方的文件前，请对方复核。后续任务从更新后的 `main` 建新分支。

目录用于区分贡献。公开仓库中的文件对所有人可见，直接推送分支需要仓库写权限。没有写权限时可从自己的 fork 提交合并请求。

## 快速复核

在仓库根目录用 Python 3.10 或更高版本运行以下命令。只需标准库，请保留断言。

```bash
python -B members/ROYthr/work/game_compare/strict_check.py members/ROYthr/work/game_compare/failures1.tsv
python -B members/ROYthr/work/game_compare/extend43.py members/ROYthr/work/game_compare/failures1.tsv
python -B members/ROYthr/work/common_order/check_static.py
```

前两项应输出 `PASS 31`，扩展检查应有 `extended_success = 0`。第三项核对 7 点块的 5,040 种排列和六组构造参数。这些检查只覆盖相应的有限实例。
