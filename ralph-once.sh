#!/bin/bash

# claude --permission-mode acceptEdits "@PRD.md @progress.txt \
# 1. Read the PRD and progress file. \
# 2. Find the next incomplete task and implement it. \
# 3. Commit your changes. \
# 4. Update progress.txt with what you did. \
# ONLY DO ONE TASK AT A TIME."


claude --permission-mode acceptEdits "/superpowers:execute-plan \
Task: bd-[first-ready-task] \
Follow TDD strictly: \
1. Write ONE failing test \
2. Show me the failure \
3. Write minimal code to pass \
4. Show me the pass \
5. Refactor if needed \
6. Commit with message referencing bd-[id] \
ONLY DO ONE TASK AT A TIME"