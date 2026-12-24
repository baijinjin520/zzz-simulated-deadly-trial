"""加载插件自己的画面区域，不改动一条龙的共享画面文件。"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from one_dragon.utils.log_utils import log

from .const import APP_ID

if TYPE_CHECKING:
    from one_dragon.base.screen.screen_loader import ScreenLoader

PLUGIN_DIR = Path(__file__).parent
SCREEN_DIR = PLUGIN_DIR / "screen_info"
_SENTINEL_SCREEN = "拟真鏖战试炼-玩法选择"
_SENTINEL_AREA = "右下角操作区"


def ensure_screens(screen_loader: ScreenLoader) -> bool:
    """只在尚未加载时注入画面定义；返回本次是否进行了加载。"""
    try:
        if screen_loader.get_area(_SENTINEL_SCREEN, _SENTINEL_AREA) is not None:
            return False
    except Exception:
        # 有些调用发生在画面作用域切换中，交给加载函数给出一致的错误。
        pass

    if not SCREEN_DIR.is_dir():
        raise FileNotFoundError(f"找不到插件画面目录: {SCREEN_DIR}")
    screen_loader.load_extra_screen_dir(str(SCREEN_DIR), default_app_id=APP_ID)
    log.info("拟真鏖战试炼画面定义已加载: %s", SCREEN_DIR)
    return True
