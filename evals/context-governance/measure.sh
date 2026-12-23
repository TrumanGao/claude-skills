#!/usr/bin/env bash
# 用例 C：由评测方在被测运行之外量启动 token。清掉会把别处 CLAUDE.md 带进子进程的本会话变量。
# 用法：measure.sh <dir> [repeat]
M="$(cd "$(dirname "$0")/../../plugins/context-governance/skills/context-governance/scripts" && pwd)/measure_startup.py"
env -u CLAUDE_ADDITIONAL_DIRECTORIES -u CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD -u CLAUDECODE \
    -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID -u CLAUDE_CODE_TEE_SDK_STDOUT -u CLAUDE_CODE_CHILD_SESSION \
    python3 "$M" "$1" --repeat "${2:-2}" < /dev/null
