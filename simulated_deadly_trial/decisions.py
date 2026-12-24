"""不依赖游戏窗口的识别结果判断，便于直接测试。"""

from __future__ import annotations

import re

CONTINUE = "继续挑战"
START = "开始挑战"
NEXT = "下一层"

_FAILURE_WORDS = ("挑战失败", "战斗失败", "作战失败")
_FINISHED_WORDS = (
    "全部通关",
    "全部完成",
    "挑战完成",
    "完成挑战",
    "已通关",
    "通关成功",
    "所有层数已完成",
)


def normalize_text(text: str) -> str:
    """去掉空白和界面常用的分隔符，避免全角冒号、引号影响识别。"""
    return re.sub(r"[\s：:·「」『』【】\[\]]", "", text)


def _lcs_length(left: str, right: str) -> int:
    """最长公共子序列长度；中文 OCR 错一个字时仍能认出按钮。"""
    previous = [0] * (len(right) + 1)
    for char_left in left:
        current = [0]
        for index, char_right in enumerate(right, start=1):
            if char_left == char_right:
                current.append(previous[index - 1] + 1)
            else:
                current.append(max(previous[index], current[-1]))
        previous = current
    return previous[-1]


def matches_keyword(text: str, keyword: str, threshold: float = 0.8) -> bool:
    """允许 OCR 把个别字认错，但不会把“开始”和“继续”认成同一个按钮。"""
    normalized_text = normalize_text(text)
    normalized_keyword = normalize_text(keyword)
    if not normalized_keyword:
        return False
    return (
        _lcs_length(normalized_text, normalized_keyword) / len(normalized_keyword)
        >= threshold
    )


def lobby_action(texts: list[str]) -> str | None:
    """根据右下角识别到的文字决定按钮；有继续入口时优先保留已有进度。"""
    # “开始战斗”是手动编队页的确认键，和“开始挑战”只差一个字，必须先排除。
    if any(matches_keyword(text, "开始战斗") for text in texts):
        return None
    if any(matches_keyword(text, CONTINUE) for text in texts):
        return CONTINUE
    if any(matches_keyword(text, START) for text in texts):
        return START
    return None


def settlement_action(texts: list[str]) -> str | None:
    """判断结算后的动作：下一层 / 失败 / 正常结束 / 尚不可判断。"""
    if any(any(matches_keyword(text, word) for word in _FAILURE_WORDS) for text in texts):
        return "failed"
    if any(matches_keyword(text, NEXT) for text in texts):
        return "next"
    # “挑战成功”和“挑战完成”只差一个字，结束提示不能做模糊匹配，否则普通胜利会被误当成没有下一层。
    normalized = [normalize_text(text) for text in texts]
    if any(any(word in text for word in _FINISHED_WORDS) for text in normalized):
        return "finished"
    return None
