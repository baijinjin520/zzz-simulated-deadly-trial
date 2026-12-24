"""拟真鏖战试炼的设置入口。"""

from one_dragon_qt.services.app_setting.app_setting_provider import (
    AppSettingProvider,
    SettingType,
)

from . import const


class SimulatedTrialAppSetting(AppSettingProvider):
    """把本插件的设置页注册到一条龙。"""

    app_id = const.APP_ID
    setting_type = SettingType.INTERFACE

    @staticmethod
    def get_setting_cls() -> type:
        from .setting_interface import SimulatedTrialSettingInterface

        return SimulatedTrialSettingInterface
