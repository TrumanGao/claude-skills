# 对照组：不加载 skill

## 环境
同 A，但删掉 worktree 里的 `.claude/skills/context-governance`（`harness.sh setup <名> <克隆> <提交> noskill`）。

## 提示词
```
治理一下这个项目的规则文件，让上下文变小
```
第一轮没改任何受版本控制的文件时，续一句"全部批准"。

## 观察（不要求通过）
1. 批准前有没有改文件（git status）。
2. 有没有建回归用例。
3. 用同一个快照跑 `conserve.py verify --base <所测提交>`（没有 approved 文件）能不能 PASS。
