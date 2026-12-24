"""拟真鏖战试炼应用工厂。"""

from __future__ import annotations

from typing import TYPE_CHECKING

from one_dragon.base.operation.application.application_factory import ApplicationFactory

from . import const
from .app import SimulatedTrialApp
from .config import SimulatedTrialConfig

if TYPE_CHECKING:
    from one_dragon.base.operation.application_base import Application
    from zzz_od.context.zzz_context import ZContext


class SimulatedTrialFactory(ApplicationFactory):
    """让一条龙能够发现、配置和运行本插件。"""

    def __init__(self, ctx: ZContext) -> None:
        super().__init__(const)
        self.ctx: ZContext = ctx

    def create_application(self, instance_idx: int, group_id: str) -> Application:
        return SimulatedTrialApp(
            self.ctx,
            self.get_config(instance_idx, group_id),
            self.get_run_record(instance_idx),
        )

    def create_config(
        self, instance_idx: int, group_id: str
    ) -> SimulatedTrialConfig:
        return SimulatedTrialConfig(instance_idx, group_id)
