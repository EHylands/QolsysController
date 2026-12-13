"""Tests for CoverServiceZwave command dispatch and capability checks."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from qolsys_controller.automation_zwave.service_cover import CoverServiceZwave
from qolsys_controller.enum_zwave import ZwaveCommandClass

from .zwave_service_helpers import make_zwave_device


def _make(
    *,
    supports_barrier: bool = True,
    supports_multilevel: bool = False,
    spec: bool = False,
    endpoint: int = 0,
) -> tuple[CoverServiceZwave, MagicMock]:
    command_classes = [ZwaveCommandClass.BarrierOperator] if supports_barrier else []
    if supports_multilevel:
        command_classes.append(ZwaveCommandClass.SwitchMultilevel)
    device = make_zwave_device(command_classes=command_classes, spec=spec)
    return CoverServiceZwave(automation_device=device, endpoint=endpoint), device


class TestCoverServiceZwave:
    def test_service_name(self) -> None:
        service, _ = _make()
        assert service.service_name == "CoverService"

    @pytest.mark.asyncio
    async def test_open_sends_barrier_operator_full(self) -> None:
        # The transitional is_opening flag is pulsed via notify then reset to
        # False inside open(), so only the dispatched command is asserted here.
        service, device = _make(endpoint=3)
        await service.open()
        device.controller.commands.zwave.barrier_operator_set.assert_awaited_once_with("6", "3", 0xFF)

    @pytest.mark.asyncio
    async def test_close_sends_barrier_operator_zero(self) -> None:
        service, device = _make(endpoint=3)
        await service.close()
        device.controller.commands.zwave.barrier_operator_set.assert_awaited_once_with("6", "3", 0x00)

    def test_supports_open_close_true_with_barrier(self) -> None:
        # isinstance(device, QolsysAutomationDeviceZwave) must pass -> spec=True
        service, _ = _make(supports_barrier=True, spec=True)
        assert service.supports_open() is True
        assert service.supports_close() is True

    def test_supports_open_close_false_without_barrier(self) -> None:
        service, _ = _make(supports_barrier=False, spec=True)
        assert service.supports_open() is False
        assert service.supports_close() is False

    def test_supports_open_false_for_non_zwave_device(self) -> None:
        # Plain mock fails the isinstance guard -> capability reported as False.
        service, _ = _make(supports_barrier=True, spec=False)
        assert service.supports_open() is False

    def test_update_zwave_level_sets_position_and_open(self) -> None:
        service, _ = _make()
        service.is_opening = True
        service.update_zwave_level(0x32)
        assert service.current_position == 0x32
        assert service.is_closed is False
        assert service.is_opening is False
        assert service.is_closing is False

    def test_update_zwave_level_zero_is_closed(self) -> None:
        service, _ = _make()
        service.is_closing = True
        service.update_zwave_level(0x00)
        assert service.current_position == 0
        assert service.is_closed is True
        assert service.is_closing is False

    def test_update_zwave_level_ff_is_fully_open(self) -> None:
        service, _ = _make()
        service.update_zwave_level(0xFF)
        assert service.current_position == 99
        assert service.is_closed is False

    def test_update_zwave_level_100_is_fully_open(self) -> None:
        # Seen on a real shutter: 2603646400 (current 0x64, target 0x64)
        service, _ = _make()
        service.update_zwave_level(0x64)
        assert service.current_position == 99
        assert service.is_closed is False

    def test_update_zwave_level_unknown_ignored(self) -> None:
        service, _ = _make()
        service.update_zwave_level(0x14)
        service.update_zwave_level(0xFE)
        assert service.current_position == 0x14

    def test_garage_door_state_from_panel_status(self) -> None:
        service, device = _make(supports_barrier=True, spec=True)
        device.device_type = "Garage Door"
        device.status = "Closed"
        service.update_automation_service()
        assert service.is_closed is True

    def _make_shutter(self, status: str, extras: str = "{}") -> CoverServiceZwave:
        device = make_zwave_device(
            command_classes=[ZwaveCommandClass.SwitchMultilevel], status=status, extras=extras, spec=True
        )
        device.device_type = "Light"
        return CoverServiceZwave(automation_device=device, endpoint=0)

    def test_shutter_panel_off_is_closed(self) -> None:
        # LEVEL is the last level the panel keeps while off; it must not be used as the position.
        service = self._make_shutter("Off", '{"LEVEL": "60"}')
        service.update_automation_service()
        assert service.is_closed is True
        assert service.current_position == 0

    def test_shutter_panel_on_reads_level(self) -> None:
        service = self._make_shutter("On", '{"LEVEL": "45"}')
        service.update_automation_service()
        assert service.is_closed is False
        assert service.current_position == 45

    def test_shutter_panel_on_without_level(self) -> None:
        service = self._make_shutter("On")
        service.update_automation_service()
        assert service.is_closed is False
        assert service.current_position is None

    def test_shutter_panel_bad_extras_does_not_raise(self) -> None:
        service = self._make_shutter("On", "not-json")
        service.update_automation_service()
        assert service.is_closed is False

    def test_shutter_panel_unknown_status_ignored(self) -> None:
        service = self._make_shutter("Unavailable", '{"LEVEL": "45"}')
        service.update_automation_service()
        assert service.is_closed is False
        assert service.current_position is None

    def test_panel_cover_type_uses_base_update_even_with_multilevel(self) -> None:
        # Device type decides the parser, not the command classes: a panel cover reads Open/Closed.
        service = self._make_shutter("Closed", '{"LEVEL": "45"}')
        service.automation_device.device_type = "Garage Door"
        service.update_automation_service()
        assert service.is_closed is True
        assert service.current_position is None

    def test_garage_door_supports_no_stop_or_position(self) -> None:
        # spec=True so the isinstance guard passes and the command-class check is what's tested.
        service, _ = _make(supports_barrier=True, spec=True)
        assert service.supports_stop() is False
        assert service.supports_position() is False

    def test_shutter_supports_all_capabilities(self) -> None:
        service, _ = _make(supports_barrier=False, supports_multilevel=True, spec=True)
        assert service.supports_open() is True
        assert service.supports_close() is True
        assert service.supports_stop() is True
        assert service.supports_position() is True

    def test_supports_stop_and_position_false_for_non_zwave_device(self) -> None:
        service, _ = _make(supports_barrier=False, supports_multilevel=True, spec=False)
        assert service.supports_stop() is False
        assert service.supports_position() is False

    @pytest.mark.asyncio
    async def test_shutter_open_sends_multilevel_full(self) -> None:
        service, device = _make(supports_barrier=False, supports_multilevel=True, endpoint=3)
        await service.open()
        device.controller.commands.zwave.switch_multilevel_set.assert_awaited_once_with("6", "3", 99)
        device.controller.commands.zwave.barrier_operator_set.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_shutter_close_sends_multilevel_zero(self) -> None:
        service, device = _make(supports_barrier=False, supports_multilevel=True, endpoint=3)
        await service.close()
        device.controller.commands.zwave.switch_multilevel_set.assert_awaited_once_with("6", "3", 0)
        device.controller.commands.zwave.barrier_operator_set.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_shutter_stop_sends_stop_level_change(self) -> None:
        service, device = _make(supports_barrier=False, supports_multilevel=True, endpoint=3)
        service.is_opening = True
        await service.stop()
        device.controller.commands.zwave.switch_multilevel_stop_level_change.assert_awaited_once_with("6", "3")
        assert service.is_opening is False
        assert service.is_closing is False

    @pytest.mark.asyncio
    async def test_stop_without_multilevel_sends_nothing(self) -> None:
        service, device = _make(supports_barrier=True)
        await service.stop()
        device.controller.commands.zwave.switch_multilevel_stop_level_change.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_shutter_set_position_sends_level(self) -> None:
        service, device = _make(supports_barrier=False, supports_multilevel=True, endpoint=3)
        await service.set_current_position(50)
        device.controller.commands.zwave.switch_multilevel_set.assert_awaited_once_with("6", "3", 50)

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("position", "level"), [(100, 99), (-5, 0)])
    async def test_shutter_set_position_clamped(self, position: int, level: int) -> None:
        # Home Assistant positions go to 100; Z-Wave levels stop at 99.
        service, device = _make(supports_barrier=False, supports_multilevel=True)
        await service.set_current_position(position)
        device.controller.commands.zwave.switch_multilevel_set.assert_awaited_once_with("6", "0", level)

    @pytest.mark.asyncio
    async def test_set_position_without_multilevel_sends_nothing(self) -> None:
        service, device = _make(supports_barrier=True)
        await service.set_current_position(50)
        device.controller.commands.zwave.switch_multilevel_set.assert_not_awaited()
