from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "simulated_deadly_trial"
AUTHOR_URL = "https://github.com/baijinjin520"
REPO_URL = f"{AUTHOR_URL}/zzz-simulated-deadly-trial"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulated_deadly_trial import const  # noqa: E402


class PackageTest(unittest.TestCase):
    def test_manifest_matches_runtime_identity(self) -> None:
        manifest = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(const.APP_ID, manifest["id"])
        self.assertEqual(const.APP_NAME, manifest["name"])
        self.assertEqual(PACKAGE.name, const.APP_ID)
        self.assertGreaterEqual(manifest["versionCode"], 1)
        cover = manifest.get("cover")
        self.assertTrue(cover)
        self.assertTrue((PACKAGE / cover).is_file())

    def test_manifest_has_real_author_and_homepage(self) -> None:
        manifest = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("baijinjin520", manifest["author"]["name"])
        self.assertEqual(AUTHOR_URL, manifest["author"]["url"])
        self.assertEqual(REPO_URL, manifest["homepage"])
        self.assertNotIn("公开前请改", json.dumps(manifest, ensure_ascii=False))

    def test_risk_tags_match_declared_capabilities(self) -> None:
        manifest = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual({"automation", "ocr"}, set(manifest["risk"]))

    def test_readme_local_images_exist(self) -> None:
        for readme, base in ((ROOT / "README.md", ROOT), (PACKAGE / "README.md", PACKAGE)):
            text = readme.read_text(encoding="utf-8")
            paths = re.findall(r'src="([^"]+)"', text)
            paths += re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
            local_images = [path for path in paths if not path.startswith("https://")]
            self.assertTrue(local_images)
            self.assertTrue(all(path.endswith(".webp") for path in local_images))
            for path in local_images:
                self.assertTrue((base / path).is_file(), f"{readme}: {path}")

    def test_usage_guides_are_in_sync(self) -> None:
        public = (ROOT / "使用说明.txt").read_text(encoding="utf-8")
        packaged = (PACKAGE / "使用说明.txt").read_text(encoding="utf-8")
        self.assertEqual(public, packaged)

    def test_public_docs_have_no_machine_paths_or_placeholders(self) -> None:
        for readme in (ROOT / "README.md", PACKAGE / "README.md"):
            for forbidden in ("D:\\JQL1.0", "D:\\DFYZZZ", "本地用户", "公开前请改"):
                self.assertNotIn(forbidden, readme.read_text(encoding="utf-8"), readme)
        for usage in (ROOT / "使用说明.txt", PACKAGE / "使用说明.txt"):
            for forbidden in ("D:\\JQL1.0", "D:\\DFYZZZ"):
                self.assertNotIn(forbidden, usage.read_text(encoding="utf-8"), usage)

    def test_modes_are_exactly_the_two_required_choices(self) -> None:
        self.assertEqual(
            {"拟真鏖战试炼", "鏖战试炼：狂澜"},
            set(const.MODE_LABELS.values()),
        )
        self.assertIn(const.MODE_SIMULATED, const.MODE_LABELS)
        self.assertIn(const.MODE_STORM, const.MODE_LABELS)

    def test_button_regions_are_inside_the_1080p_canvas(self) -> None:
        document = yaml.safe_load(
            (PACKAGE / "screen_info" / "simulated_deadly_trial_modes.yml").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual("simulated_deadly_trial", document["app_id"])
        names = {area["area_name"] for area in document["area_list"]}
        self.assertTrue(
            {
                "拟真-卡片",
                "狂澜-卡片",
                "右下角操作区",
                "挑战结果-信息区",
                "手册-拟真标题",
                "手册-狂澜标题",
                "手册-拟真前往",
                "手册-狂澜前往",
                "前往确认-按钮区",
            }
            <= names
        )
        for area in document["area_list"]:
            x1, y1, x2, y2 = area["pc_rect"]
            self.assertTrue(0 <= x1 < x2 <= 1920)
            self.assertTrue(0 <= y1 < y2 <= 1080)


if __name__ == "__main__":
    unittest.main()
