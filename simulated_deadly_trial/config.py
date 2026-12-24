"""拟真鏖战试炼的插件设置。"""

from __future__ import annotations

from one_dragon.base.operation.application.application_config import ApplicationConfig

from . import const


class SimulatedTrialConfig(ApplicationConfig):
    """只保存玩法选择；自动战斗等设置仍由一条龙统一管理。"""

    def __init__(self, instance_idx: int, group_id: str) -> None:
        super().__init__(
            app_id=const.APP_ID,
            instance_idx=instance_idx,
            group_id=group_id,
        )

    @property
    def trial_mode(self) -> str:
        """当前选择的玩法，只可能是 MODE_SIMULATED 或 MODE_STORM。"""
        value = self.get("trial_mode", const.MODE_SIMULATED)
        return value if value in const.MODE_LABELS else const.MODE_SIMULATED

    @trial_mode.setter
    def trial_mode(self, value: str) -> None:
        if value not in const.MODE_LABELS:
            raise ValueError(f"不支持的玩法选项: {value}")
        self.update("trial_mode", value)
