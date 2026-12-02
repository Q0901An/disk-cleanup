#!/usr/bin/env python3
"""Read-only macOS disk usage scanner.

The scanner prints JSON and never deletes files. Paths are reported so a user
can review them before deciding whether any individual item should be removed.
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
from pathlib import Path
from typing import Iterable

HOME = Path.home()
MIN_TOP_LEVEL_BYTES = 50 * 1024**2
DEFAULT_LIMIT = 15


def run(args: list[str], timeout: int = 30) -> list[str]:
    """Run a read-only command and return stdout lines."""
    try:
        result = subprocess.run(
            args,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.stdout.strip().splitlines() if result.stdout else []
    except (subprocess.TimeoutExpired, OSError):
        return []


def human_size(byte_count: int) -> str:
    """Format bytes using binary units."""
    value = float(byte_count)
    for unit in ("B", "KB", "MB", "GB", "TB", "PB"):
        if value < 1024 or unit == "PB":
            if unit == "B":
                return f"{int(value)}B"
            return f"{value:.1f}{unit}"
        value /= 1024
    return f"{value:.1f}PB"


def parse_du_kib(line: str) -> tuple[int, str] | None:
    """Parse one `du -sk` output line into bytes and path."""
    size_text, separator, path = line.partition("\t")
    if not separator:
        return None
    try:
        return int(size_text) * 1024, path
    except ValueError:
        return None


def sized_paths(paths: Iterable[Path], timeout: int = 60) -> list[dict]:
    """Return deduplicated disk usage records for the supplied paths."""
    unique_paths = list(dict.fromkeys(os.fspath(path) for path in paths))
    if not unique_paths:
        return []

    records = []
    for line in run(["du", "-sk", *unique_paths], timeout=timeout):
        parsed = parse_du_kib(line)
        if parsed is None:
            continue
        byte_count, path = parsed
        records.append(
            {
                "path": path,
                "size": human_size(byte_count),
                "bytes": byte_count,
            }
        )
    return records


def scan_top_level(
    root: Path,
    min_bytes: int = MIN_TOP_LEVEL_BYTES,
    limit: int = DEFAULT_LIMIT,
) -> list[dict]:
    """Scan direct children of a directory and sort them by size."""
    if not root.is_dir():
        return []

    try:
        paths = [
            entry
            for entry in root.iterdir()
            if not entry.name.startswith(".") and not entry.is_symlink()
        ]
    except OSError:
        return []

    records = [record for record in sized_paths(paths) if record["bytes"] >= min_bytes]
    records.sort(key=lambda record: record["bytes"], reverse=True)
    return records[:limit]


def find_large_files(root: Path, min_bytes: int, limit: int) -> list[dict]:
    """Find regular, non-hidden files recursively without following symlinks."""
    if not root.is_dir():
        return []

    records = []
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = [
            name
            for name in dirnames
            if not name.startswith(".") and not (Path(directory) / name).is_symlink()
        ]
        for filename in filenames:
            if filename.startswith("."):
                continue
            path = Path(directory) / filename
            try:
                file_stat = path.stat(follow_symlinks=False)
            except OSError:
                continue
            if not stat.S_ISREG(file_stat.st_mode) or file_stat.st_size < min_bytes:
                continue
            records.append(
                {
                    "path": os.fspath(path),
                    "size": human_size(file_stat.st_size),
                    "bytes": file_stat.st_size,
                    "modified": file_stat.st_mtime,
                }
            )

    records.sort(key=lambda record: record["bytes"], reverse=True)
    return records[:limit]


def find_code_sign_clones() -> list[dict]:
    """Find code-signing copies under macOS temporary folders."""
    paths = [
        Path(line)
        for line in run(
            [
                "find",
                "/private/var/folders",
                "-maxdepth",
                "4",
                "-type",
                "d",
                "-name",
                "code_sign_clone",
                "-print",
            ]
        )
    ]
    records = sized_paths(paths)
    records.sort(key=lambda record: record["bytes"], reverse=True)
    return records


def get_disk_overview() -> list[str]:
    """Show the writable data volume first, followed by the root volume."""
    return run(["df", "-h", "/System/Volumes/Data", "/"])


def main() -> None:
    output = {
        "disk": get_disk_overview(),
        "downloads": find_large_files(
            HOME / "Downloads", MIN_TOP_LEVEL_BYTES, DEFAULT_LIMIT
        ),
        "containers": scan_top_level(HOME / "Library" / "Containers"),
        "group_containers": scan_top_level(HOME / "Library" / "Group Containers"),
        "caches": scan_top_level(HOME / "Library" / "Caches"),
        "app_support": scan_top_level(
            HOME / "Library" / "Application Support", 100 * 1024**2
        ),
        "developer": scan_top_level(HOME / "Library" / "Developer"),
        "logs": scan_top_level(HOME / "Library" / "Logs"),
        "trash": scan_top_level(HOME / ".Trash"),
        "code_sign_clones": find_code_sign_clones(),
        "movies": scan_top_level(HOME / "Movies", 100 * 1024**2, 10),
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
