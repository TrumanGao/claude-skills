# claude-skills

Truman 自己的 skill 源仓库，按 Claude Code 插件市场（plugin marketplace）的结构组织，参照 anthropics/skills。

## 结构

- `.claude-plugin/marketplace.json`：市场清单，名字 `truman-skills`。
- `plugins/<名字>/`：一个插件。`.claude-plugin/plugin.json` 是插件清单，`skills/<名字>/` 是分发出去的 skill 本体。
- `evals/<名字>/`：这个 skill 的评测用例和结果。只用于维护，不在 `plugins/` 里，不随插件分发。

## 安装到项目

插件方式（本机，或配好 git 凭据的环境）：

```
/plugin marketplace add TrumanGao/claude-skills
/plugin install context-governance@truman-skills
```

复制方式：把 `plugins/<名字>/skills/<名字>/` 整个目录复制到项目的 `.claude/skills/` 或 `~/.claude/skills/`。

## 维护

skill 是通用工具，运行在各项目之上：不引用、不依赖任何具体项目，改它时也不受装它的项目的规则约束。改 skill 后先跑它在 `evals/` 下的评测，变差的改动撤回。

检查清单格式：`claude plugin validate .`
