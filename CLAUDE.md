# claude-skills

- 本仓是仓库主人自己的 skill 源仓库（插件市场）。skill 是通用工具：不写任何具体项目的名字、路径、案例和数据；被拿来测试的项目，它的规则只约束被测的运行，不约束本仓的维护。
- 分发的 skill 在 `plugins/<名字>/skills/<名字>/`；各项目装的占位引用在 `stubs/<名字>/SKILL.md`；评测在 `evals/<名字>/`，不放进 `plugins/`。
- 改 skill 前读它的全部文件；改完跑 `claude plugin validate .` 和它的评测，变差的改动撤回。
- 回答和仓库文档用中文，skill 本体保持英文。
- 改动直接提交到 main 并推送。
