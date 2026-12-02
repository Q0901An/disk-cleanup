---
name: disk-cleanup
description: '扫描并解释 macOS 磁盘空间占用，协助用户逐项审查缓存、安装包和应用数据后再清理。只在用户明确确认具体项目后执行删除；适用于磁盘空间不足、系统数据异常或定期维护。'
---

# Disk Cleanup

## Safety boundaries

- Scanning is read-only. Never delete anything during the scan.
- After presenting candidates, ask about every selected item separately and wait for an explicit `y` or `n` before acting on that item.
- Never batch-delete, and never infer permission from a general request such as "clean my disk".
- A large directory is not automatically junk. Inspect the contents, ownership, modification time, and whether it contains user-created data.
- Never delete application bundles, Photos libraries, notes, chat history, keychains, licenses, cloud placeholders, Time Machine data, or macOS system directories.
- For content owned by an application, prefer that application's own storage controls. Do not treat every `Data/Documents` directory as a cache.
- Treat symlinks and aliases as untrusted. Resolve and inspect the real target before proposing deletion.

## Workflow

### 1. Scan

Run the bundled scanner first:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/disk-cleanup/scripts/scan_disk.py"
```

If it fails, inspect only the relevant directories with read-only commands such as `df`, `du`, `find`, and `stat`.

### 2. Inspect candidates

For each large item, determine:

- Exact path and size
- Which application owns it
- Whether it is regenerable cache, a downloaded/installer file, or user content
- What is lost by removing it, including downloads, login state, drafts, or chat history
- Whether the owning application must be closed first

Read [references/cleanup-categories.md](references/cleanup-categories.md) when classification is unclear.

### 3. Present a review list

Show current free space and a table with these columns:

| # | Category | Exact path | Size | Impact |
|---|----------|------------|------|--------|
| 1 | Regenerable cache | `~/Library/Caches/example` | 1.2GB | Rebuilt when needed |

Ask the user which numbered items they want to review. Do not recommend an item as safe merely because of its size or directory name.

### 4. Confirm one item at a time

For each selected item, ask one question in this form:

> Confirm item N: <category> at <exact path> (approximately X). This will remove <impact>. Proceed? Reply `y` or `n`.

Wait for the answer before moving to the next item. A response selecting several numbers authorizes review, not deletion; each item still needs its own confirmation.

### 5. Execute only the confirmed item

1. Ask the user to quit the owning application when deleting its data could race with a running process.
2. Request permission for the exact confirmed path if the environment requires it.
3. Delete only that exact path. Do not use a wildcard, an unresolved variable, or a parent directory.
4. If macOS returns `Operation not permitted`, stop and give the user an exact manual route. Do not broaden access or delete a neighboring directory.
5. Verify the item is gone or reduced to protected metadata, then ask about the next selected item.

### 6. Report

Report each item as completed, failed, or skipped. Include the before/after free space and any app that needs a restart or login.

## Guardrails

- Do not delete `~/Library/Containers/.../Data/Documents` by default; many apps store real documents, drafts, or downloaded media there.
- Do not empty Trash, remove local snapshots, or alter system caches without a separate, item-specific explanation and confirmation.
- Keep enough free space for macOS virtual memory and updates; avoid filling the disk during cleanup.
- If the user asks to share scan output publicly, warn that file and application names can reveal personal information.
