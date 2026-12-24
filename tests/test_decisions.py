from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulated_deadly_trial.decisions import (  # noqa: E402
    CONTINUE,
    NEXT,
    START,
    lobby_action,
    matches_keyword,
    normalize_text,
    settlement_action,
)


class DecisionTest(unittest.TestCase):
    def test_text_normalization_removes_ocr_spacing_and_quotes(self) -> None:
        self.assertEqual("鏖战试炼狂澜", normalize_text("「 鏖战试炼：狂澜 」"))
        self.assertEqual("开始挑战", normalize_text("开 始 挑 战"))

    def test_continue_wins_when_both_entries_are_visible(self) -> None:
        self.assertEqual(CONTINUE, lobby_action(["开始挑战", "继续挑战"]))
        self.assertEqual(CONTINUE, lobby_action([" 继 续 挑 战 "]))
        self.assertEqual(START, lobby_action(["开始挑战"]))
        self.assertIsNone(lobby_action(["挑战", "返回"]))

    def test_team_selection_start_button_is_not_clicked_as_start_challenge(self) -> None:
        # 手动编队页的“开始战斗”必须留给玩家，不能被模糊认成“开始挑战”。
        self.assertIsNone(lobby_action(["开始战斗"]))
        self.assertEqual(START, lobby_action(["开始挑战"]))

    def test_real_ocr_misread_of_label_is_still_recognized(self) -> None:
        # 用户提供的真实截图中，OCR 把“拟真鏖战试炼”认成了“拟真塵战试炼”。
        self.assertTrue(matches_keyword("「擬真塵战试炼」", "拟真鏖战试炼", 0.65))
        self.assertTrue(matches_keyword("「塵战试炼：狂澜」", "鏖战试炼：狂澜", 0.65))
        self.assertFalse(matches_keyword("开始挑战", "继续挑战", 0.65))

    def test_next_layer_is_not_confused_with_a_finished_screen(self) -> None:
        self.assertEqual("next", settlement_action(["挑战成功", NEXT]))
        self.assertEqual("finished", settlement_action(["挑战成功", "全部完成"]))
        self.assertIsNone(settlement_action(["挑战成功"]))

    def test_failure_takes_priority_over_a_stale_next_label(self) -> None:
        self.assertEqual("failed", settlement_action(["下一层", "挑战失败"]))


if __name__ == "__main__":
    unittest.main()
