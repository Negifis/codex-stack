---
name: task-start
description: Start a GitLab issue in an isolated branch and worktree when work is not already underway. Use for start-issue requests; continuing an existing issue keeps its branch and task.
---

# Start an Issue

1. Read the issue with `glab issue view <N>` and inspect existing branches and merge requests. Reuse an existing task/branch when it already owns the issue; distinguish exact issue matches from incidental digits.
2. Infer a concise branch name from the issue and preserve user-specified names. Inspect the current Git state and choose an explicit base; do not overwrite unrelated work.
3. Create an isolated Git worktree through the installed supported mechanism. Standard `git worktree add` is available; a Codex CLI `--worktree` path may be used only with the syntax and limitations reported by the current `--help`. Verify the resulting branch, absolute directory, and worktree registration.
4. Create a separate visible Codex task only when the user explicitly asks for a new task. Use `list_projects` and `create_thread` with the returned project and supported environment. For the current task, keep its identity and set its title with the native task-title tool when appropriate.
5. Record issue, acceptance criteria, branch, worktree, and verified progress in task-local state when the work is long. Do not require a missing checkpoint helper or skill.
6. Continue implementation, review and completion through `team-mode`; use `development-verification` for relevant check evidence.

Resume by a real task/session ID returned by the runtime; do not treat an issue title as a session ID. Starting an issue does not authorize creating an external issue, pushing, merging, deploying, or deleting worktrees.
