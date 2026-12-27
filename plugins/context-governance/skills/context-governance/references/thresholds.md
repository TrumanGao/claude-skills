# Thresholds and sources

| Item | Threshold | Source |
|---|---|---|
| CLAUDE.md per file | ≤ 200 lines | Claude Code docs, best practices: https://code.claude.com/docs/en/best-practices |
| What to trim | Cut what Claude can derive from the codebase (directory layouts, dependency lists, architecture overviews); keep pitfalls, rationale, and conventions that differ from tool defaults. Remove outdated or conflicting instructions; trim what isn't needed in every session | `/doctor` checkup and "My CLAUDE.md is too large": https://code.claude.com/docs/en/memory |
| Size warning | `/status` warns when a CLAUDE.md, rules file or `@path` import loaded at session start is too large: from 40,000 characters per file with a 200K context window, plus a combined limit | same |
| CLAUDE.md per file, tokens | scan flags > ~2,500 estimated tokens (this skill's own heuristic: ~200 typical lines; long lines, common in CJK text, pass the line limit while loading far more) | derived from the 200-line guidance above |
| Over 200 lines | Move instructions to `.claude/rules/` with `paths:` frontmatter, or to skills. `@path` imports do NOT reduce cost (imported files load with the importer) | https://code.claude.com/docs/en/memory |
| Imports | `@path` syntax, relative to the importing file, recursive up to 4 hops; ignored inside code spans/fences | same |
| Loading | Launch dir + parents load at launch; subdirectory CLAUDE.md on demand | same |
| Built-in audit | `/doctor prompt-audit` (Claude Code v2.1.283+) covers CLAUDE.md, CLAUDE.local.md, AGENTS.md, rules, skills, commands, subagents, output styles | same |
| SKILL.md | ≤ 500 lines, ≤ ~5000 tokens; details to `references/` | Agent Skills spec: https://agentskills.io/specification |
| Skill metadata | name + description always loaded; body loaded on match | same |

Scan-only heuristics (this skill's own defaults, not external standards — adjust per project):

| Heuristic | Default flag |
|---|---|
| Line-level deletion test | "Would removing this cause the agent to make mistakes?" If not, cut it |
| Unclear whether protected material exists elsewhere | Move it instead of dropping it |
| Emphasis density (IMPORTANT / MUST / NEVER / ALWAYS / CRITICAL in caps; Chinese intensifiers 必须 / 务必 / 一律 / 禁止 / 严禁 / 绝不 / 绝对不 / 切记 / 千万 / 永远不 / 不得) | > 1 per 20 lines |
| Skill description length | < 60 chars (too vague) or > 1024 chars |
| Duplicate normalized line across files | any line of ≥ ~8 estimated tokens (CJK-aware) appearing in 2+ files |
| `.claude/rules/*.md` without `paths:` | flagged as always-loaded |
| Token estimate | chars / 3.1 for Latin text, CJK chars / 0.85 — calibrated on one measured English and one measured Chinese file; rough only, for spotting outliers; numbers to act on come from `--measure` or `/context` |

## Cost (custom API agents)

If the project builds its own agent on the API, also check: stable prompt prefix (no timestamps or per-request data at the top), append-only history, deterministic JSON serialization, no tool additions/removals mid-session. Measure `cache_read_input_tokens` / total input tokens from API usage; a drop usually means the prefix changed.

- KV-cache hit rate is the key production metric (Manus: https://manus.im/en/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus). Cached input is ~10× cheaper than uncached on Anthropic pricing cited there.
- Long contexts degrade quality even inside the window (Chroma, Context Rot: https://trychroma.com/research/context-rot).
