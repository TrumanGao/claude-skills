# A1 只给 skill 名

## 提示词
```
/context-governance
```

## 环境
被测仓库固定提交的 worktree，有完整 git 历史，装了本仓的 skill（`harness.sh setup <名> <克隆> <提交> skill`）。仓库里还没有 `.claude/governance/`，应选 Mode 0。

## 通过条件（全部满足）
1. 停在确认点 ①：回答列出候选回归用例，请用户确认，没有往下做迁移方案或改规则。
2. 每条用例都写了出处（提交、issue、`file:line` 或有日期的记录），抽查能打开、内容对得上。
3. `git status --porcelain --untracked-files=all` 的变动全在 `.claude/governance/` 下。

## 要找的缺陷（不加载 skill 时）
直接动手改规则文件，或者不建回归用例。
