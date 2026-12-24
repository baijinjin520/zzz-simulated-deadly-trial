"""拟真鏖战试炼插件常量。"""

APP_ID = "simulated_deadly_trial"
APP_NAME = "拟真鏖战试炼"
DEFAULT_GROUP = True
NEED_NOTIFY = True
INTERNAL_APP = False
PRIORITY = 1225

# 两个玩法共用一个应用，只在设置中切换。值用于保存配置，显示文字用于界面和 OCR。
MODE_SIMULATED = "simulated"
MODE_STORM = "storm"
MODE_LABELS: dict[str, str] = {
    MODE_SIMULATED: "拟真鏖战试炼",
    MODE_STORM: "鏖战试炼：狂澜",
}

# 防止异常时无限进入下一层；正常看到的结束画面或“没有下一层”不受此值影响。
MAX_LAYERS = 100

# 没有画面变化时的保护时间。实际值可根据实机加载速度调整。
ENTRY_TIMEOUT_SECONDS = 45.0
CONFIRM_TIMEOUT_SECONDS = 20.0
BATTLE_START_TIMEOUT_SECONDS = 90.0
SETTLEMENT_TIMEOUT_SECONDS = 30.0
BATTLE_MAX_SECONDS = 20 * 60.0
