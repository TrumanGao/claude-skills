# claude-skills

- 本仓是仓库主人自己的 skill 源仓库（插件市场）。skill 是通用工具：不写任何具体项目的名字、路径、案例和数据；被拿来测试的项目，它的规则只约束被测的运行，不约束本仓的维护。
- 分发的 skill 在 `plugins/<名字>/skills/<名字>/`；评测在 `evals/<名字>/`，不放进 `plugins/`。
- 项目只装 stub：`python3 stubs/make_stub.py <名字>` 生成 `stubs/<名字>/SKILL.md`，原样复制到项目的 `.claude/skills/<名字>/SKILL.md`；描述改了要重新生成并同步到装了它的项目。
- 改 skill 前读它的全部文件；改完跑 `claude plugin validate .`、`python3 stubs/make_stub.py --check` 和它的评测，变差的改动撤回。
- 回答和仓库文档用中文，skill 本体保持英文。
- 改动直接提交到 main 并推送。
- 待定：context-governance 要不要加"反哺"（把真实运行中发现的问题沉淀回 skill），等它在真实仓库跑过一两次再定。材料是各仓库的治理报告 `.claude/governance/audits/<日期>.md`，用 `gh api -X GET search/code -f q='path:.claude/governance/audits user:TrumanGao'` 找，读完带证据向仓库主人提方案；定了以后删掉这一条。
- 待定：context-governance 评测用例 D（允许回归，被测提交为 12/12 瘦身前的 c9bb62a9d）旧的那条链因额度中断作废，已花约 $104；回归做法已按它的分析改过（评测报告第五轮），新做法要用 D 的提交重跑一条新链才看得出效果，按新做法估约 $20–30，跑不跑由仓库主人定。H（缩短 skill 描述后不再调 Skill）等那次的回归数据再定。详见 `evals/context-governance/results/2026-12-23.md`；定了以后删掉这一条。
