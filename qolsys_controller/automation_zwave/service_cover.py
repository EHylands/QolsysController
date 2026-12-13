from __future__ import annotations

import json
import logging
from json import JSONDecodeError
from typing import TYPE_CHECKING

from qolsys_controller.automation.service_cover import CoverService
from qolsys_controller.enum_zwave import ZwaveCommandClass

if TYPE_CHECKING:
    from qolsys_controller.automation.device import QolsysAutomationDevice


LOGGER = logging.getLogger(__name__)


class CoverServiceZwave(CoverService):
    def __init__(
        self,
        automation_device: QolsysAutomationDevice,
        endpoint: int,
    ) -> None:
        super().__init__(automation_device=automation_device, endpoint=endpoint)

    async def open(self) -> None:
        self.is_opening = True
        self.is_closing = False
        self._is_opening = False

        if ZwaveCommandClass.BarrierOperator in self.automation_device.command_class_list:  # type: ignore[attr-defined]
            await self.automation_device.controller.commands.zwave.barrier_operator_set(
                self.automation_device.virtual_node_id, str(self.endpoint), 0xFF
            )

        elif ZwaveCommandClass.SwitchMultilevel in self.automation_device.command_class_list:  # type: ignore[attr-defined]
            await self.automation_device.controller.commands.zwave.switch_multilevel_set(
                self.automation_device.virtual_node_id, str(self.endpoint), 99
            )

    async def close(self) -> None:
        self.is_opening = False
        self.is_closing = True
        self._is_closing = False

        if ZwaveCommandClass.BarrierOperator in self.automation_device.command_class_list:  # type: ignore[attr-defined]
            await self.automation_device.controller.commands.zwave.barrier_operator_set(
                self.automation_device.virtual_node_id, str(self.endpoint), 0x00
            )
        elif ZwaveCommandClass.SwitchMultilevel in self.automation_device.command_class_list:  # type: ignore[attr-defined]
            await self.automation_device.controller.commands.zwave.switch_multilevel_set(
                self.automation_device.virtual_node_id, str(self.endpoint), 0
            )

    async def stop(self) -> None:
        if ZwaveCommandClass.SwitchMultilevel not in self.automation_device.command_class_list:  # type: ignore[attr-defined]
            LOGGER.error("%s - cover does not support SwitchMultilevel command class", self.prefix)
            return

        self.is_opening = False
        self.is_closing = False

        await self.automation_device.controller.commands.zwave.switch_multilevel_stop_level_change(
            self.automation_device.virtual_node_id, str(self.endpoint)
        )

    async def set_current_position(self, position: int) -> None:
        if ZwaveCommandClass.SwitchMultilevel not in self.automation_device.command_class_list:  # type: ignore[attr-defined]
            LOGGER.error("%s - cover does not support SwitchMultilevel command class", self.prefix)
            return

        # SwitchMultilevel levels are 0-99
        await self.automation_device.controller.commands.zwave.switch_multilevel_set(
            self.automation_device.virtual_node_id, str(self.endpoint), max(0, min(position, 99))
        )

    def supports_open(self) -> bool:
        from qolsys_controller.automation_zwave.device import QolsysAutomationDeviceZwave

        if isinstance(self.automation_device, QolsysAutomationDeviceZwave):
            command_class_list = self.automation_device.command_class_list
            return (
                ZwaveCommandClass.BarrierOperator in command_class_list
                or ZwaveCommandClass.SwitchMultilevel in command_class_list
            )

        LOGGER.error("%s - supports_open - Error, not a QolsysAutomationDeviceZwave", self.prefix)
        return False

    def supports_close(self) -> bool:
        from qolsys_controller.automation_zwave.device import QolsysAutomationDeviceZwave

        if isinstance(self.automation_device, QolsysAutomationDeviceZwave):
            command_class_list = self.automation_device.command_class_list
            return (
                ZwaveCommandClass.BarrierOperator in command_class_list
                or ZwaveCommandClass.SwitchMultilevel in command_class_list
            )

        LOGGER.error("%s - supports_close - Error, not a QolsysAutomationDeviceZwave", self.prefix)
        return False

    def supports_stop(self) -> bool:
        from qolsys_controller.automation_zwave.device import QolsysAutomationDeviceZwave

        if isinstance(self.automation_device, QolsysAutomationDeviceZwave):
            return ZwaveCommandClass.SwitchMultilevel in self.automation_device.command_class_list

        LOGGER.error("%s - supports_stop - Error, not a QolsysAutomationDeviceZwave", self.prefix)
        return False

    def supports_position(self) -> bool:
        from qolsys_controller.automation_zwave.device import QolsysAutomationDeviceZwave

        if isinstance(self.automation_device, QolsysAutomationDeviceZwave):
            return ZwaveCommandClass.SwitchMultilevel in self.automation_device.command_class_list

        LOGGER.error("%s - supports_position - Error, not a QolsysAutomationDeviceZwave", self.prefix)
        return False

    def update_zwave_level(self, level: int) -> None:
        # SwitchMultilevel report value: 0x00 closed, 0x01-0x63 position, 0xFF fully open (older devices), 0xFE unknown
        # Some shutters also report 0x64 (100) when fully open, outside the 0-99 range
        if level in (0x64, 0xFF):
            level = 99

        if level > 99:
            LOGGER.debug("%s - ignoring level report: 0x%02X", self.prefix, level)
            return

        self.is_opening = False
        self.is_closing = False
        self.current_position = level
        self.is_closed = level == 0

    def update_automation_service(self) -> None:
        # Panel cover types (Garage Door) report Open/Closed; let the base class read them
        if self.automation_device.device_type != "Light":
            super().update_automation_service()
            return

        # Covers converted from a panel Light report status On/Off and extras["LEVEL"].
        # LEVEL keeps the last level while off (see LightServiceZwave), so only trust it while on.
        status = self.automation_device.status.lower()
        if status == "off":
            self.update_zwave_level(0)
            return

        if status != "on":
            return

        self.is_closed = False
        try:
            level = json.loads(self.automation_device.extras).get("LEVEL")
            if level is not None:
                self.update_zwave_level(int(level))

        except (JSONDecodeError, ValueError, TypeError, AttributeError):
            LOGGER.error(
                "%s - update_automation_service - error parsing extras: %s", self.prefix, self.automation_device.extras
            )
