"""生成一条龙可直接导入的 ZIP；只收集插件根里的运行文件。"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_NAME = "simulated_deadly_trial"
PACKAGE = ROOT / PLUGIN_NAME
DIST = ROOT / "dist"

EXCLUDED_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def main() -> int:
    if not (PACKAGE / "factory.py").is_file():
        print("找不到插件，请先检查目录", file=sys.stderr)
        return 1
    DIST.mkdir(exist_ok=True)
    output = DIST / f"{PLUGIN_NAME}.zip"
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(PACKAGE.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(PACKAGE)
            if any(part in EXCLUDED_NAMES for part in relative.parts):
                continue
            if path.suffix.lower() in EXCLUDED_SUFFIXES:
                continue
            archive.write(path, f"{PLUGIN_NAME}/{relative.as_posix()}")
    print(f"已生成：{output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
