# claude-skills

个人 skill 源仓库，按 Claude Code 插件市场（plugin marketplace）的结构组织，参照 anthropics/skills。

## 结构

- `.claude-plugin/marketplace.json`：市场清单，名字 `truman-skills`。
- `stubs/`：各项目装的占位引用，`TEMPLATE.md` 是格式，`make_stub.py` 生成和检查。
- `plugins/<名字>/`：一个插件。`.claude-plugin/plugin.json` 是插件清单，`skills/<名字>/` 是分发出去的 skill 本体。
- `evals/<名字>/`：这个 skill 的评测用例和结果。只用于维护，不在 `plugins/` 里，不随插件分发。

## 安装到项目

统一用占位引用（stub）：项目里只放一个短指引，调用时从本仓取最新版执行，以后只改本仓一处。

1. 把本仓的 `stubs/<名字>/SKILL.md` 原样复制到项目的 `.claude/skills/<名字>/SKILL.md`，提交。
2. 项目里原来有这个 skill 的完整副本的，用 stub 覆盖它；以后在本仓改，不在项目里改。

stub 由 `stubs/make_stub.py` 按 `stubs/TEMPLATE.md` 生成：名字、描述和 `disable-model-invocation` 照抄真 skill，正文是固定的三步（拉取本仓到 `~/.cache/claude-skills`、读真 skill 照做、拉不到就停）和一句"要改到本仓改、先读 `CLAUDE.md`"。新增 skill 或改了 skill 的描述后跑 `python3 stubs/make_stub.py <名字>` 重新生成，再把新 stub 复制到装了它的项目。

不用的方式：插件安装（`/plugin marketplace add`）实测云端新会话不会按项目设置自动安装；复制整个 skill 目录不会更新。

## 维护

改本仓的 skill 时不受装它的项目的规则约束；收录标准和引用规则在 `CLAUDE.md`。改 skill 后先跑它在 `evals/` 下的评测，变差的改动撤回。

检查：`claude plugin validate .`；`python3 stubs/make_stub.py --check`（每个 skill 都有 stub 且和真 skill 一致）。

## 致谢

`blind-spots` 的思路参考了 [unknown-unknowns](https://github.com/yangkaiwen2002/unknown-unknowns)（MIT，David Yang）。
