"""检查可安装包的身份、目录和元数据；不启动游戏。"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_NAME = "simulated_deadly_trial"
PACKAGE = ROOT / PLUGIN_NAME


def _const_value(name: str) -> str:
    tree = ast.parse((PACKAGE / "const.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == name
            and isinstance(node.value, ast.Constant)
        ):
            return str(node.value.value)
    raise AssertionError(f"const.py 缺少字符串常量 {name}")


def validate(release: bool) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []
    required = (
        "__init__.py",
        "app.py",
        "app_setting.py",
        "config.py",
        "const.py",
        "factory.py",
        "plugin.json",
        "README.md",
        "setting_interface.py",
    )
    for name in required:
        if not (PACKAGE / name).is_file():
            errors.append(f"缺少 {PLUGIN_NAME}/{name}")

    manifest = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("id") != PLUGIN_NAME:
        errors.append("plugin.json 的 id 与插件目录不一致")
    if manifest.get("name") != _const_value("APP_NAME"):
        errors.append("plugin.json 的 name 与 APP_NAME 不一致")
    if manifest.get("versionCode", 0) < 1:
        errors.append("versionCode 必须是正整数")

    forbidden = (
        "requirements.txt",
        "pyproject.toml",
        "setup.py",
        "setup.cfg",
    )
    for name in forbidden:
        if (PACKAGE / name).exists():
            errors.append(f"安装包内不应包含依赖声明文件 {name}")

    # 一条龙安装 ZIP 时只复制插件根及其子树，插件不能引用仓库里的测试或脚本。
    for path in PACKAGE.rglob("*.py"):
        if path.is_symlink():
            errors.append(f"插件内不允许符号链接: {path}")
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level > 0:
                continue
            if isinstance(node, ast.ImportFrom) and node.module:
                if node.module.startswith("tests"):
                    errors.append(f"{path.name} 引用了测试目录")

    author_name = str(manifest.get("author", {}).get("name", ""))
    homepage = str(manifest.get("homepage", ""))
    placeholders = (not homepage.startswith("https://github.com/") or homepage.rstrip("/") == "https://github.com")
    if placeholders:
        message = "发布前请把 plugin.json 的作者署名和 homepage 改成你的 GitHub 信息"
        if release:
            errors.append(message)
        else:
            warnings.append(message)

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--release", action="store_true", help="发布时启用更严格的署名检查")
    args = parser.parse_args()
    errors, warnings = validate(release=args.release)
    for warning in warnings:
        print(f"提示：{warning}")
    for error in errors:
        print(f"错误：{error}", file=sys.stderr)
    if errors:
        return 1
    print("插件结构检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
