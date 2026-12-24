"""拟真鏖战试炼：从快捷手册进入，并按当前画面推进挑战。"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, ClassVar

from one_dragon.base.geometry.point import Point
from one_dragon.base.operation.application import application_const
from one_dragon.base.operation.operation_base import OperationResult
from one_dragon.base.operation.operation_edge import node_from
from one_dragon.base.operation.operation_node import operation_node
from one_dragon.base.operation.operation_round_result import OperationRoundResult
from one_dragon.base.screen import screen_utils
from one_dragon.utils.log_utils import log
from zzz_od.application.zzz_application import ZApplication
from zzz_od.operation.back_to_normal_world import BackToNormalWorld

from . import const
from .config import SimulatedTrialConfig
from .decisions import (
    CONTINUE,
    NEXT,
    START,
    lobby_action,
    matches_keyword,
    normalize_text,
    settlement_action,
)
from .screens import ensure_screens

if TYPE_CHECKING:
    from cv2.typing import MatLike


class SimulatedTrialApp(ZApplication):
    """一个应用处理两种玩法，只使用一条龙已有的自动战斗和按键。"""

    STATUS_FINISHED: ClassVar[str] = "试炼完成"
    STATUS_FAILED: ClassVar[str] = "试炼失败"

    def __init__(
        self,
        ctx,
        config: SimulatedTrialConfig | None = None,
        run_record=None,
    ) -> None:
        super().__init__(
            ctx=ctx,
            app_id=const.APP_ID,
            op_name=const.APP_NAME,
            run_record=run_record,
        )
        if config is None:
            config = SimulatedTrialConfig(
                instance_idx=self.ctx.current_instance_idx,
                group_id=application_const.DEFAULT_GROUP_ID,
            )
        self.config: SimulatedTrialConfig = config
        self._select_started_at: float | None = None
        self._confirm_started_at: float | None = None
        self._idle_since: float | None = None
        self._stage: str = "between"
        self._battle_active: bool = False
        self._battle_count: int = 0
        self._battle_started_at: float = 0.0
        self._settlement_since: float | None = None
        self._next_clicked_at: float = 0.0
        self._last_lobby_click: str | None = None
        self._last_lobby_click_at: float = 0.0
        self._team_start_clicked_at: float = 0.0
        self._manual_team_notified: bool = False
        self._last_result_probe: float = 0.0
        self._plaque_clicked_at: float = 0.0

    def handle_init(self) -> None:
        super().handle_init()
        ensure_screens(self.ctx.screen_loader)
        self._select_started_at = None
        self._confirm_started_at = None
        self._idle_since = None
        self._stage = "between"
        self._battle_active = False
        self._battle_count = 0
        self._battle_started_at = 0.0
        self._settlement_since = None
        self._next_clicked_at = 0.0
        self._last_lobby_click = None
        self._last_lobby_click_at = 0.0
        self._team_start_clicked_at = 0.0
        self._manual_team_notified = False
        self._last_result_probe = 0.0
        self._plaque_clicked_at = 0.0

    @operation_node(name="准备自动战斗", is_start_node=True)
    def prepare(self) -> OperationRoundResult:
        """提前加载一条龙当前的自动战斗配置，失败时不让流程继续空转。"""
        try:
            self.ctx.auto_battle_context.init_auto_op(
                sub_dir="auto_battle",
                op_name=self.ctx.battle_assistant_config.auto_battle_config,
            )
        except Exception as exc:
            log.error("加载一条龙自动战斗配置失败: %s", exc, exc_info=True)
            return self.round_fail(f"无法加载一条龙的自动战斗配置：{exc}")

        log.info("本次选择玩法：%s", const.MODE_LABELS[self.config.trial_mode])
        return self.round_success()

    @node_from(from_name="准备自动战斗")
    @operation_node(name="返回大世界")
    def return_to_world(self) -> OperationRoundResult:
        op = BackToNormalWorld(self.ctx, ensure_normal_world=True)
        return self.round_by_op_result(op.execute())

    @node_from(from_name="返回大世界")
    @operation_node(name="打开快捷手册-作战")
    def open_handbook(self) -> OperationRoundResult:
        return self.round_by_goto_screen(
            screen_name="快捷手册-作战",
            success_wait=2.0,
            retry_wait=1.5,
        )

    @node_from(from_name="打开快捷手册-作战")
    @operation_node(name="进入拟真鏖战试炼", node_max_retry_times=12)
    def enter_category(self) -> OperationRoundResult:
        """在快捷手册左侧分类列表中选择目标玩法。"""
        area = self.ctx.screen_loader.get_area("快捷手册", "分类列表")
        if area is None:
            return self.round_fail("一条龙缺少快捷手册分类列表区域")
        return self.round_by_ocr_and_click(
            self.last_screenshot,
            target_cn="拟真鏖战试炼",
            area=area,
            lcs_percent=0.65,
            pre_delay=0.2,
            success_wait=2.0,
            retry_wait=1.2,
            remove_whitespace=True,
        )

    @node_from(from_name="进入拟真鏖战试炼")
    @operation_node(name="按设置点击玩法前往")
    def choose_handbook_entry(self) -> OperationRoundResult:
        """快捷手册里两个玩法各有一个“前往”，只点击设置选中的那一行。"""
        now = time.monotonic()
        if self._select_started_at is None:
            self._select_started_at = now

        simulated_label = self._ocr_in_area("手册-拟真标题")
        storm_label = self._ocr_in_area("手册-狂澜标题")
        has_simulated = any(
            matches_keyword(text, "拟真鏖战试炼", threshold=0.65)
            for text, _ in simulated_label
        )
        has_storm = any(
            matches_keyword(text, "鏖战试炼：狂澜", threshold=0.65)
            for text, _ in storm_label
        )

        if has_simulated and has_storm:
            mode = self.config.trial_mode
            area_name = (
                "手册-拟真前往"
                if mode == const.MODE_SIMULATED
                else "手册-狂澜前往"
            )
            choices = self._ocr_in_area(area_name)
            point = self._point_for_text(choices, "前往")
            if point is None:
                return self.round_retry(f"{area_name} 没有识别到“前往”", wait=0.4)
            clicked = self.ctx.controller.click(point)
            if not clicked:
                return self.round_retry("点击选中玩法的“前往”失败", wait=0.5)
            log.info("按设置点击“前往”：%s", const.MODE_LABELS[mode])
            return self.round_success(wait=1.2)

        if now - self._select_started_at > const.ENTRY_TIMEOUT_SECONDS:
            seen = [text for text, _ in simulated_label + storm_label]
            return self.round_fail(
                f"快捷手册里没有同时看到两个玩法卡片，无法按设置选择；识别到：{seen}"
            )
        return self.round_wait("等待快捷手册的两个玩法卡片", wait=0.4)

    @node_from(from_name="按设置点击玩法前往")
    @operation_node(name="确认前往玩法")
    def confirm_handbook_entry(self) -> OperationRoundResult:
        """点击“前往”后只确认弹窗里的确定/确认，不点击其它同名按钮。"""
        now = time.monotonic()
        if self._confirm_started_at is None:
            self._confirm_started_at = now

        choices = self._ocr_in_area("前往确认-按钮区")
        point = self._point_for_exact_text(choices, "确定")
        if point is None:
            point = self._point_for_exact_text(choices, "确认")
        if point is None:
            # 弹窗出现的位置可能随版本变化；只在上面的区域一直找不到时才扩大到全屏，
            # 且只接受“确定”或“确认”这两种完整按钮文字。
            choices = self._ocr_full_screen()
            point = self._point_for_exact_text(choices, "确定")
            if point is None:
                point = self._point_for_exact_text(choices, "确认")

        if point is not None:
            if not self.ctx.controller.click(point):
                return self.round_retry("点击前往确认弹窗失败", wait=0.5)
            log.info("已点击前往确认弹窗")
            return self.round_success(wait=2.0)

        if now - self._confirm_started_at > const.CONFIRM_TIMEOUT_SECONDS:
            return self.round_fail("点击“前往”后没有看到确定/确认弹窗，不能跳过确认")
        return self.round_wait("等待前往确认弹窗", wait=0.4)

    @node_from(from_name="确认前往玩法")
    @operation_node(name="自动挑战与下一层")
    def play(self) -> OperationRoundResult:
        """按画面决定开始/继续、启动自动战斗、结算和进入下一层。"""
        now = time.monotonic()
        screen = self.last_screenshot
        if screen is None:
            return self.round_wait("等待游戏画面", wait=0.3)

        if self._battle_active:
            return self._tick_battle(screen, now)

        if self._stage == "settlement":
            return self._tick_settlement(screen, now)

        if self._stage == "after_next":
            return self._tick_after_next(screen, now)

        return self._tick_between(screen, now)

    @node_from(from_name="自动挑战与下一层", status=STATUS_FINISHED)
    @operation_node(name="通过游戏界面收尾")
    def finish_to_world(self) -> OperationRoundResult:
        op = BackToNormalWorld(self.ctx, ensure_normal_world=True)
        return self.round_by_op_result(op.execute())

    def _tick_between(self, screen: MatLike, now: float) -> OperationRoundResult:
        """处理大厅、编队页和战斗画面；编队页不会替“开始挑战”选择角色。"""
        if self._try_choose_plaque_mode(screen, now):
            return self.round_wait("等待装备/玩法入口打开", wait=0.5)

        entries = self._ocr_in_area("右下角操作区", screen)

        team_start = self._point_for_text(entries, "开始战斗")
        if team_start is not None:
            self._idle_since = None
            if self._last_lobby_click == START:
                # 新开一层时队伍为空，选哪些角色由玩家决定。玩家点“开始战斗”后继续轮询。
                if not self._manual_team_notified:
                    log.info("进入手动编队页：请选择角色，选好后点击右下角“开始战斗”，插件随后自动接手")
                    self._manual_team_notified = True
                return self.round_wait("等待你在编队页手动选择角色", wait=0.5)

            # “继续挑战”以及结算后的下一层会带出已有队伍，可以直接进入战斗。
            if (
                self._team_start_clicked_at == 0.0
                or now - self._team_start_clicked_at > 8.0
            ):
                if not self.ctx.controller.click(team_start):
                    return self.round_retry("点击“开始战斗”失败", wait=0.5)
                self._team_start_clicked_at = now
                log.info("编队已预填，点击“开始战斗”")
            return self.round_wait("等待编队页进入战斗", wait=0.5)

        choice = lobby_action([text for text, _ in entries])
        if choice is not None:
            if (
                self._last_lobby_click == choice
                and now - self._last_lobby_click_at < 3.0
            ):
                return self.round_wait("等待挑战入口响应", wait=0.4)

            point = self._point_for_text(entries, choice)
            if point is None:
                return self.round_retry(f"识别到 {choice} 却找不到点击位置", wait=0.4)
            if not self.ctx.controller.click(point):
                return self.round_retry(f"点击 {choice} 失败", wait=0.5)
            self._last_lobby_click = choice
            self._last_lobby_click_at = now
            self._team_start_clicked_at = 0.0
            self._manual_team_notified = False
            self._idle_since = None
            log.info("点击大厅按钮：%s", choice)
            return self.round_wait(wait=1.0)

        try:
            in_battle = self.ctx.auto_battle_context.is_normal_attack_btn_available(screen)
        except Exception as exc:
            log.error("判断战斗画面失败: %s", exc, exc_info=True)
            return self.round_fail(f"无法识别战斗画面：{exc}")
        if in_battle:
            return self._start_battle(now)

        if self._idle_since is None:
            self._idle_since = now
        if now - self._idle_since > const.BATTLE_START_TIMEOUT_SECONDS:
            return self.round_fail(
                "大厅按钮没有带我们进入战斗。请把当前画面发给开发者补认按钮或确认弹窗；"
                f"右下角识别到：{[text for text, _ in entries]}"
            )
        return self.round_wait("等待大厅按钮或战斗画面", wait=0.35)

    def _start_battle(self, now: float) -> OperationRoundResult:
        if self._battle_count >= const.MAX_LAYERS:
            return self.round_fail(f"已达到单次运行的安全上限 {const.MAX_LAYERS} 层，停止继续冒险")
        self._battle_count += 1
        self.ctx.auto_battle_context.start_auto_battle()
        self._battle_active = True
        self._battle_started_at = now
        self._idle_since = None
        self._last_lobby_click = None
        self._team_start_clicked_at = 0.0
        self._manual_team_notified = False
        self._last_result_probe = 0.0
        log.info("检测到战斗画面，启动一条龙自动战斗（第 %d 层）", self._battle_count)
        return self.round_wait(wait=0.2)

    def _tick_battle(self, screen: MatLike, now: float) -> OperationRoundResult:
        if now - self._battle_started_at > const.BATTLE_MAX_SECONDS:
            self.ctx.auto_battle_context.stop_auto_battle()
            self._battle_active = False
            return self.round_fail("这一层自动战斗超时，已停止自动战斗")

        # 这个玩法的失败倒计时和挑战结果页不是一条龙的通用普通战斗结算外观。
        # 在自动战斗继续按键前先由插件识别，避免在结算页一直空打或误点“重播”。
        if now - self._last_result_probe >= 0.6:
            self._last_result_probe = now
            if screen_utils.is_target_screen(
                self.ctx, screen, screen_name="迷失之地-战斗失败"
            ):
                return self._leave_failure_countdown(now)
            if self._is_target_result(screen):
                self.ctx.auto_battle_context.stop_auto_battle()
                self._battle_active = False
                self._stage = "settlement"
                self._settlement_since = now
                log.info("已看到本玩法的“挑战结果”页面，停止自动战斗并处理结算")
                return self.round_wait(wait=0.5)

        try:
            self.ctx.auto_battle_context.check_battle_state(
                screen,
                self.last_screenshot_time,
                check_battle_end_normal_result=True,
            )
        except Exception as exc:
            self.ctx.auto_battle_context.stop_auto_battle()
            self._battle_active = False
            log.error("自动战斗状态检查失败: %s", exc, exc_info=True)
            return self.round_fail(f"自动战斗出错，已停止：{exc}")

        if self.ctx.auto_battle_context.last_check_end_result is not None:
            result = self.ctx.auto_battle_context.last_check_end_result
            self.ctx.auto_battle_context.stop_auto_battle()
            self._battle_active = False
            self._stage = "settlement"
            self._settlement_since = now
            log.info("自动战斗检测到结束：%s", result)
            return self.round_wait(wait=0.5)

        wait = self.ctx.battle_assistant_config.screenshot_interval
        return self.round_wait(wait=wait)

    def _leave_failure_countdown(self, now: float) -> OperationRoundResult:
        """角色阵亡后点“撤退”进入失败结算，不点“重播”消耗时间反复重打。"""
        self.ctx.auto_battle_context.stop_auto_battle()
        self._battle_active = False
        area = self.ctx.screen_loader.get_area("迷失之地-战斗失败", "按钮-撤退")
        if area is None:
            return self.round_fail("一条龙缺少失败倒计时画面的撤退按钮区域")
        if not self.ctx.controller.click(area.rect.center):
            return self.round_retry("点击失败画面的“撤退”失败", wait=0.5)
        self._stage = "settlement"
        self._settlement_since = now
        log.info("角色阵亡，已点击“撤退”进入结算；不会自动点“重播”")
        return self.round_wait(wait=1.2)

    def _tick_settlement(self, screen: MatLike, now: float) -> OperationRoundResult:
        entries = self._ocr_in_area("右下角操作区", screen)
        info = self._ocr_in_area("挑战结果-信息区", screen)
        primary_action = settlement_action([text for text, _ in entries])
        info_action = settlement_action([text for text, _ in info])

        if primary_action == "failed" or info_action == "failed":
            return self.round_fail("这是失败结算，已停止；不会自动消耗资源重打")

        if primary_action == "next":
            point = self._point_for_text(entries, NEXT)
            if point is None:
                return self.round_retry("识别到“下一层”却找不到点击位置", wait=0.4)
            if not self.ctx.controller.click(point):
                return self.round_retry("点击“下一层”失败", wait=0.5)
            self._stage = "after_next"
            self._next_clicked_at = now
            self._settlement_since = None
            self._idle_since = None
            log.info("已点击“下一层”")
            return self.round_wait(wait=0.5)

        if primary_action == "finished" or info_action == "finished":
            return self.round_success(self.STATUS_FINISHED)

        if (
            self._settlement_since is not None
            and now - self._settlement_since > const.SETTLEMENT_TIMEOUT_SECONDS
        ):
            return self.round_fail(
                "结算画面没有出现“下一层”、完成或失败提示，无法判断结果；"
                f"按钮区识别到：{[text for text, _ in entries]}，"
                f"结果区识别到：{[text for text, _ in info]}"
            )
        return self.round_wait("等待结算画面加载", wait=0.5)

    def _tick_after_next(self, screen: MatLike, now: float) -> OperationRoundResult:
        """点击“下一层”后先确认按钮已消失，避免点击没生效却误以为已进入下一场。"""
        if now - self._next_clicked_at < 0.6:
            return self.round_wait("确认“下一层”点击结果", wait=0.3)
        entries = self._ocr_in_area("右下角操作区", screen)
        if any(matches_keyword(text, NEXT) for text, _ in entries):
            if now - self._next_clicked_at > 8.0:
                return self.round_fail(
                    f"点击“下一层”后画面没有变化；识别到：{[text for text, _ in entries]}"
                )
            return self.round_wait("等待进入下一层", wait=0.4)
        self._stage = "between"
        self._idle_since = now
        log.info("“下一层”按钮已消失，继续判断大厅或战斗画面")
        return self.round_wait(wait=0.2)

    def _is_target_result(self, screen: MatLike) -> bool:
        info = self._ocr_in_area("挑战结果-信息区", screen)
        return any(
            matches_keyword(text, "挑战结果", threshold=0.7)
            for text, _ in info
        )

    def _try_choose_plaque_mode(self, screen: MatLike, now: float) -> bool:
        """确认传送后若还出现两块玩法立牌，就再按设置点一次并等待进入大厅。"""
        simulated_label = self._ocr_in_area("拟真-文字", screen)
        storm_label = self._ocr_in_area("狂澜-文字", screen)
        has_simulated = any(
            matches_keyword(text, "拟真鏖战试炼", threshold=0.65)
            for text, _ in simulated_label
        )
        has_storm = any(
            matches_keyword(text, "鏖战试炼：狂澜", threshold=0.65)
            for text, _ in storm_label
        )
        if not (has_simulated and has_storm):
            return False

        if self._plaque_clicked_at == 0.0 or now - self._plaque_clicked_at > 8.0:
            mode = self.config.trial_mode
            area_name = "拟真-卡片" if mode == const.MODE_SIMULATED else "狂澜-卡片"
            area = self.ctx.screen_loader.get_area("拟真鏖战试炼-玩法选择", area_name)
            if area is not None and self.ctx.controller.click(area.rect.center):
                self._plaque_clicked_at = now
                log.info("在玩法入口按设置选择：%s", const.MODE_LABELS[mode])
        return True

    def _ocr_in_area(
        self,
        area_name: str,
        screen: MatLike | None = None,
    ) -> list[tuple[str, Point]]:
        """只识别指定按钮区域，返回文字和可直接点击的 1080p 坐标。"""
        if screen is None:
            screen = self.last_screenshot
        if screen is None:
            return []
        area = self.ctx.screen_loader.get_area("拟真鏖战试炼-玩法选择", area_name)
        if area is None:
            log.error("缺少画面区域：%s", area_name)
            return []
        x1, y1, x2, y2 = area.rect.x1, area.rect.y1, area.rect.x2, area.rect.y2
        crop = screen[y1:y2, x1:x2]
        result: list[tuple[str, Point]] = []
        for item in self.ctx.ocr.ocr(crop):
            text = item.data.strip()
            if not text:
                continue
            center = item.rect.center
            result.append((text, Point(x1 + center.x, y1 + center.y)))
        return result

    def _ocr_full_screen(self, screen: MatLike | None = None) -> list[tuple[str, Point]]:
        """整屏文字只用于确认弹窗的完整按钮文字后备查找，不用于自由点击。"""
        if screen is None:
            screen = self.last_screenshot
        if screen is None:
            return []
        return [
            (item.data.strip(), Point(item.rect.center.x, item.rect.center.y))
            for item in self.ctx.ocr.ocr(screen)
            if item.data.strip()
        ]

    @staticmethod
    def _point_for_text(entries: list[tuple[str, Point]], target: str) -> Point | None:
        normalized_target = normalize_text(target)
        candidates = [
            point
            for text, point in entries
            if normalized_target in normalize_text(text)
            or matches_keyword(text, target)
        ]
        if not candidates:
            return None
        # 遇到同名文字时取最靠近屏幕右下角的那个，它更可能是主操作按钮。
        return max(candidates, key=lambda point: point.x + point.y)

    @staticmethod
    def _point_for_exact_text(
        entries: list[tuple[str, Point]], target: str
    ) -> Point | None:
        """只接受等于按钮文字的结果，避免点到包含“确认”的标题或说明。"""
        normalized_target = normalize_text(target)
        candidates = [
            point
            for text, point in entries
            if normalize_text(text) == normalized_target
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda point: point.x + point.y)

    def after_operation_done(self, result: OperationResult) -> None:
        """无论成功、失败、异常还是被人为停止，都关闭本插件启动的自动战斗。"""
        try:
            self.ctx.auto_battle_context.stop_auto_battle()
        except Exception:
            log.error("收尾时停止自动战斗失败", exc_info=True)
        super().after_operation_done(result)
