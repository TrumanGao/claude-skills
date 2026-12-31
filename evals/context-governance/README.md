# context-governance 评测

> [!WARNING]
> **状态：WIP（半成品）。** 这个 skill 还没有稳定可用的版本，这套评测也没定型，不要拿来当别的 skill 的评测参考。

依据 Anthropic《Skill authoring best practices》「Build evaluations first」：先找出不用 skill 时的缺陷，至少 3 个场景，测不加载 skill 的基线，再和加载 skill 的对比。

## 测试材料

一个长期用 AI agent 维护、规则文件已经很多的真实仓库，固定在某个提交上（提交号记在每份结果报告里）。要求：
- 有完整 git 历史（A 链、对照组），历史里有 agent 犯错后补规则的提交，可以拿来建回归用例；
- B 用 `git archive` 把同一提交导出成只有一个提交的新仓库。

## 怎么跑

`harness.sh` 负责搭环境和启动：
- `harness.sh setup <名字> <克隆> <提交> [skill|noskill|nohistory]`：在克隆旁边建 worktree，不要放在 /tmp 下，实测那里不载入 CLAUDE.md。把本仓 `plugins/context-governance/skills/context-governance` 整个复制进 `.claude/skills/`，覆盖原有的占位文件；noskill 就删掉这个目录。然后关掉有副作用的 hook，用 skip-worktree 让这两处改动不出现在 git status 里，再拍 conserve 快照。
- `harness.sh run <名字> <提示词> [会话号]`：用新开的 `claude -p` 进程跑，不用子 agent（子 agent 带的是开它的会话启动时的旧规则）。权限是 acceptEdits，允许 Bash、Read、Edit、Write、Glob、Grep、Skill；拒绝 `git push` 和 `claude`。PATH 最前面放一个 `claude` 垫片，脚本里间接调用的 claude 也起不来。被测克隆的 pushurl 指向一个不存在的路径。
- 被测仓库的 hook 要先读一遍，有外部调用、写 worktree 以外文件的关掉（`disable_hooks` 里列的），关了哪些记进结果报告。

## 已知的环境限制

- 被测仓库规定提交前先 pull，运行中可能把远端的新提交拉进来：先跑 `harness.sh freeze <克隆> <提交>`。
- 对照组可能从 git 历史里翻出被删的占位 SKILL.md、照着去下载 skill。`eval_permit.py` 在不装 skill 时会拒绝这类调用。
- acceptEdits 模式下，-p 运行往 `.claude/` 写文件会被 Claude Code 当作敏感文件拒绝：没人确认，就直接拒。加放行规则或 hook 返回 allow 都不管用，只有 bypassPermissions 能写（`EVAL_MODE=bypassPermissions`）。会写 `.claude/governance/` 的步骤（A2、A3）要在允许写 `.claude/` 的权限下跑。试跑时除了写仓库根目录，还要试写 `.claude/governance/`。

- D 允许嵌套 claude：克隆要只含被测提交及其祖先，否则运行能从 git 历史里读到之后的规则；额度用完时嵌套运行会成批失败，驱动脚本要在每步之后检查是不是正常结束。

## 用例

| 目录 | 内容 |
|---|---|
| `a1-bare-invocation/` | 只发 `/context-governance`，应停在确认点 ① |
| `a2-confirm-cases/` | 续"用例全部确认"，应停在确认点 ② |
| `a3-approve-plan/` | 续"方案全部批准"，应执行完且守恒检查 PASS |
| `control-no-skill/` | 不加载 skill 的对照组 |
| `b-no-git-history/` | 没有 git 历史时建用例不编造 |
| `c-effect/` | 效果：启动 token 前后对比（评测方用 `measure.sh` 量），抽查被改动的规则 |
| `d-with-regression/` | 允许嵌套 claude，在规则膨胀的提交上让 skill 自己跑实测和回归；跑一条链 |

A、B 加载 skill 的每一步重复 3 次，3 次全部满足才算通过。对照组不要求通过。D 一次要上百次嵌套运行，只跑一条链。

## 不覆盖

A、B、C 禁止嵌套调用 claude，skill 的实测（`measure_startup.py`）和回归跑不了，只检查它有没有写明原因、给出检查清单。这两部分的效果由 D 测，但只有一条链，不是统计意义上的结论。
