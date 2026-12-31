# claude-skills

- 本仓是仓库主人自己的 skill 源仓库（插件市场）。被拿来测试的项目，它的规则只约束被测的运行，不约束本仓的维护。
- 分发的 skill 在 `plugins/<名字>/skills/<名字>/`；评测在 `evals/<名字>/`，不放进 `plugins/`。
- 改 skill 前读它的全部文件；改完跑 `claude plugin validate .`、`python3 stubs/make_stub.py --check` 和它的评测，变差的改动撤回。
- 回答和仓库文档用中文，skill 本体保持英文。
- 改动直接提交到 main 并推送。
- 待定：context-governance 要不要加"反哺"（把真实运行中发现的问题沉淀回 skill），等它在真实仓库跑过一两次再定。材料是各仓库的治理报告 `.claude/governance/audits/<日期>.md`，用 `gh api -X GET search/code -f q='path:.claude/governance/audits user:TrumanGao'` 找，读完带证据向仓库主人提方案；定了以后删掉这一条。

## 收录标准

新收录和每次改 skill 都按这几条查，不符合的先改好再提交：

- 不关心使用者是谁：任何人、任何项目拿到都能用。正文、参考文件、脚本里不写死使用者的个人信息、路径、仓库、账户、配置文件、目录结构，也不写具体项目的案例和数据。
- 需要背景信息时，写清要哪类信息，让模型在它运行的环境里自己找（对话、项目的说明文件、文件名和内容）；找不到又会改变结论的才问使用者。不要求使用者为它建配置文件。
- 自包含：不引用项目里的规则文件，也不依赖别的 skill 才能运行；用到的参考文件和脚本都放在 skill 自己的目录里。
- 离开某个项目的目录结构就不能用的 skill，留在那个项目里，不收进来。
- 某次任务临时定的范围和条件不写进 skill。

## 状态标识

没有标识的就是可用。状态由仓库主人定，用词取自 repostatus.org，弃用用 deprecated：

- `wip`：半成品，还没有稳定可用的版本。`suspended`：没做完、暂停了。`unsupported`：能用，不再维护。`deprecated`：弃用，写明用什么替代。
- 标在这几处：`SKILL.md` 描述最前面（如 `[WIP - unfinished, do not use]`）；frontmatter 的 `metadata.status`；正文标题下的 `> [!WARNING]`，写明状态和遇到时怎么做；`plugin.json`、`marketplace.json` 的描述最前面；它的评测 README 开头。名字不改。标完重新生成 stub 并同步到项目。
- `wip`、`suspended`、`deprecated` 的 skill 不运行（用户知道状态后仍要用的除外），也不拿来当写别的 skill 或评测的参考。

## 在项目里引用

- 项目里只放占位文件（stub）：`python3 stubs/make_stub.py <名字>` 生成 `stubs/<名字>/SKILL.md`，原样复制到项目的 `.claude/skills/<名字>/SKILL.md`。不复制 skill 正文，不在项目里改；项目自己的触发条件和补充要求写在项目的规则文件里。
- 改 skill 只在本仓改。描述或 `stubs/TEMPLATE.md` 改了，重新生成全部受影响的 stub，同步到装了它的项目。
