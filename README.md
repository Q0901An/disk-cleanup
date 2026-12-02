# Disk Cleanup Skill for Codex

> 一个把“别误删”放在第一位的 macOS 磁盘清理 Skill。

`disk-cleanup` 为 Codex 提供一套可审查、可中止的磁盘维护流程：先扫描空间占用，再解释每个大目录的来源与风险，最后由用户逐项确认是否清理。

它不是一键清理工具。Codex 不会因为一句“帮我清理磁盘”就执行批量删除，也不会把聊天记录、笔记、照片、草稿或下载媒体当作普通缓存处理。

## 为什么做这个项目

macOS 的“系统数据”通常由应用容器、缓存、下载内容、日志和用户文件共同组成。只看文件夹大小很容易误判，而直接执行批量删除可能造成聊天记录、离线视频或项目文件永久丢失。

这个 Skill 将清理过程拆成三个明确阶段：

1. **只读扫描**：列出磁盘空间、应用容器、缓存、下载文件和临时副本。
2. **风险解释**：说明每项内容是什么、删除后会发生什么、是否可能包含用户数据。
3. **逐项确认**：每个清理项单独询问 `y/n`，未确认的内容保持不变。

## Safety model

- 扫描不会修改磁盘。
- 每个清理项目都会先显示准确路径、大小和影响。
- 用户必须对每个项目单独回复 `y` 或 `n`，不存在一键批量删除。
- 聊天记录、笔记、草稿、照片、下载媒体和其他用户内容不会被当作普通缓存。
- 脚本不联网、不上传数据，也不包含统计或遥测。

扫描结果会包含本机文件路径和应用名称。公开发布终端输出前，请先检查其中是否有隐私信息。

## Requirements

- macOS
- Python 3.10 或更高版本
- 支持 skills 的 Codex 环境

## Install

```bash
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/disk-cleanup"
git clone https://github.com/Q0901An/disk-cleanup.git "$SKILL_DIR"
```

如果你已经下载了仓库压缩包，也可以直接把整个仓库目录放到：

```text
${CODEX_HOME:-$HOME/.codex}/skills/disk-cleanup
```

安装后重新打开 Codex，或在新任务中请求检查磁盘空间。

## Usage

可以直接对 Codex 说：

```text
检查一下我的磁盘是否需要清理
```

也可以手动运行只读扫描脚本：

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/disk-cleanup/scripts/scan_disk.py"
```

脚本输出 JSON，便于 Codex 继续分析。它不会删除任何文件。

## Update

如果通过 Git 安装：

```bash
git -C "${CODEX_HOME:-$HOME/.codex}/skills/disk-cleanup" pull
```

## Uninstall

```bash
rm -rf "${CODEX_HOME:-$HOME/.codex}/skills/disk-cleanup"
```

## Development

运行基本校验：

```bash
python3 -m py_compile scripts/scan_disk.py
python3 scripts/scan_disk.py | python3 -m json.tool >/dev/null
```

## License

MIT License. See [LICENSE](LICENSE).
