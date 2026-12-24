"""拟真鏖战试炼设置页。"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtWidgets import QVBoxLayout, QWidget
from qfluentwidgets import CaptionLabel, FluentIcon

from one_dragon.base.config.config_item import ConfigItem
from one_dragon_qt.services.app_setting.app_setting_provider import GroupIdMixin
from one_dragon_qt.utils.config_utils import get_prop_adapter
from one_dragon_qt.widgets.setting_card.combo_box_setting_card import (
    ComboBoxSettingCard,
)
from one_dragon_qt.widgets.vertical_scroll_interface import VerticalScrollInterface

from . import const
from .config import SimulatedTrialConfig

if TYPE_CHECKING:
    from zzz_od.context.zzz_context import ZContext


class SimulatedTrialSettingInterface(VerticalScrollInterface, GroupIdMixin):
    """只提供玩法选择，避免与一条龙的自动战斗和按键设置重复。"""

    def __init__(self, ctx: ZContext, parent: QWidget | None = None) -> None:
        super().__init__(
            content_widget=None,
            object_name="simulated_deadly_trial_setting_interface",
            nav_text_cn=const.APP_NAME,
            parent=parent,
        )
        self.ctx: ZContext = ctx
        self.config: SimulatedTrialConfig | None = None
        self.mode_opt: ComboBoxSettingCard | None = None

    def get_content_widget(self) -> QWidget:
        widget = QWidget(self)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        intro = CaptionLabel(
            "进入快捷手册的“拟真鏖战试炼”后，插件会按这里的选项选择右侧的玩法。\n"
            "战斗沿用一条龙当前的自动战斗配置；开始和结束也沿用一条龙已有按键，无需另外设置。",
            widget,
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)

        self.mode_opt = ComboBoxSettingCard(
            icon=FluentIcon.GAME,
            title="要挑战的玩法",
            content="拟真鏖战试炼：原有挑战；鏖战试炼：狂澜：另一套挑战。选择后立即保存。",
        )
        layout.addWidget(self.mode_opt)
        layout.addStretch(1)
        return widget

    def on_interface_shown(self) -> None:
        super().on_interface_shown()
        self.config = self.ctx.run_context.get_config(
            app_id=const.APP_ID,
            instance_idx=self.ctx.current_instance_idx,
            group_id=self.group_id,
        )
        options = [
            ConfigItem(const.MODE_LABELS[key], key)
            for key in (const.MODE_SIMULATED, const.MODE_STORM)
        ]
        self.mode_opt.set_options_by_list(options)
        self.mode_opt.init_with_adapter(
            get_prop_adapter(self.config, "trial_mode")
        )
