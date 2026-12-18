from __future__ import annotations

import json
import logging
from typing import TYPE_CHECKING

from qolsys_controller.automation.device import QolsysAutomationDevice
from qolsys_controller.automation.service_meter import MeterService
from qolsys_controller.automation.service_sensor import SensorService
from qolsys_controller.automation_zwave.service_battery import BatteryServiceZwave
from qolsys_controller.automation_zwave.service_central_scene import CentralSceneServiceZwave
from qolsys_controller.automation_zwave.service_cover import CoverServiceZwave
from qolsys_controller.automation_zwave.service_light import LightServiceZwave
from qolsys_controller.automation_zwave.service_lock import LockServiceZwave
from qolsys_controller.automation_zwave.service_meter import MeterServiceZwave
from qolsys_controller.automation_zwave.service_notification import NotificationServiceZwave, zwave_notification_kinds
from qolsys_controller.automation_zwave.service_outlet import OutletServiceZwave
from qolsys_controller.automation_zwave.service_sensor import SensorServiceZwave
from qolsys_controller.automation_zwave.service_siren import SirenServiceZwave
from qolsys_controller.automation_zwave.service_status import StatusServiceZwave
from qolsys_controller.automation_zwave.service_thermostat import ThermostatServiceZwave
from qolsys_controller.automation_zwave.service_valve import ValveServiceZwave
from qolsys_controller.enum_qolsys import AutomationDeviceProtocol, QolsysMeterType, map_to_qolsys_meter_scale
from qolsys_controller.enum_zwave import (
    CENTRAL_SCENE_EVENT_NAME,
    CENTRAL_SCENE_PANEL_KEY_ATTRIBUTE,
    DEVICE_CLASSES,
    ZWAVE_NOTIFICATION_EVENT_UNKNOWN,
    CentralSceneKeyAttribute,
    ThermostatOperatingState,
    ZwaveCommandClass,
    ZwaveDeviceClass,
    ZwaveNotificationCommand,
)

if TYPE_CHECKING:
    from qolsys_controller.controller import QolsysController


LOGGER = logging.getLogger(__name__)


class QolsysAutomationDeviceZwave(QolsysAutomationDevice):
    def __init__(self, controller: QolsysController, zwave_dict: dict[str, str], dict: dict[str, str]) -> None:
        super().__init__(controller, dict)

        # Base Z-Wave Device Properties
        self._id: str = zwave_dict.get("_id", "")
        self._node_id: str = zwave_dict.get("node_id", "")
        self._node_name: str = zwave_dict.get("node_name", "")
        self._node_type: str = zwave_dict.get("node_type", "")
        self._node_status: str = zwave_dict.get("node_status", "")
        self._partition_id: str = zwave_dict.get("partition_id", "")
        self._node_secure_cmd_cls: str = zwave_dict.get("node_secure_cmd_cls", "")
        self._node_battery_level: str = zwave_dict.get("node_battery_level", "")
        self._is_node_listening_node: str = zwave_dict.get("is_node_listening_node", "")
        self._basic_report_value: str = zwave_dict.get("basic_report_value", "")
        self._switch_multilevel_report_value: str = zwave_dict.get("switch_multilevel_report_value", "")
        self._basic_device_type: str = zwave_dict.get("basic_device_type", "")
        self._generic_device_type: str = zwave_dict.get("generic_device_type", "")
        self._specific_device_type: str = zwave_dict.get("specific_device_type", "")
        self._num_secure_command_class: str = zwave_dict.get("num_secure_command_class", "")
        self._secure_command_class: str = zwave_dict.get("secure_command_class", "")
        self._manufacture_id: str = zwave_dict.get("manufacture_id", "")
        self._product_type: str = zwave_dict.get("product_type", "")
        self._device_protocol: str = zwave_dict.get("device_protocol", "")
        self._paired_status: str = zwave_dict.get("paired_status", "")
        self._is_device_sleeping: str = zwave_dict.get("is_device_sleeping", "")
        self._is_device_hidden: str = zwave_dict.get("is_device_hidden", "")
        self._last_updated_date: str = zwave_dict.get("last_updated_date", "")
        self._endpoint = zwave_dict.get("endpoint", "")

        self._command_class_list: str = ""
        self._meter_capabilities: str = ""
        self._multisensor_capabilities: str = ""
        self._multi_channel_details: str = ""
        self._central_scene_supported: str = ""
        self._notification_capabilities: str = ""

        # Set protocol before running setters that add protocol-specific services
        self._protocol = AutomationDeviceProtocol.ZWAVE

        self.command_class_list = zwave_dict.get("command_class_list", "")
        self.multi_channel_details = zwave_dict.get("multi_channel_details", "")
        self._endpoint_details = zwave_dict.get("endpoint_details", "")

        # Fix Meter multichannel endpoint
        self._FIX_MULTICHANNEL_METER_ENDPOINT: bool = False

        # Add Base Services
        endpoint = int(self.end_point) if self.end_point.isdigit() else 0
        self.service_add_status_service(endpoint=endpoint)
        self.service_add_battery_service(endpoint=endpoint)
        self.multisensor_capabilities: str = zwave_dict.get("multisensor_capabilities", "")
        self.meter_capabilities: str = zwave_dict.get("meter_capabilities", "")
        self.central_scene_supported: str = zwave_dict.get("central_scene_supported", "")
        self.notification_capabilities: str = zwave_dict.get("notification_capabilities", "")

        super().update_automation_services()

    def update_zwave_device(self, data: dict[str, str]) -> None:
        self.start_batch_update()

        if "multisensor_capabilities" in data:
            self.multisensor_capabilities = data.get("multisensor_capabilities", "")

        if "meter_capabilities" in data:
            self.meter_capabilities = data.get("meter_capabilities", "")

        if "node_status" in data:
            self.node_status = data.get("node_status", "")

        if "command_class_list" in data:
            self.command_class_list = data.get("command_class_list", "")

        if "multi_channel_details" in data:
            self.multi_channel_details = data.get("multi_channel_details", "")

        if "central_scene_supported" in data:
            self.central_scene_supported = data.get("central_scene_supported", "")

        if "notification_capabilities" in data:
            self.notification_capabilities = data.get("notification_capabilities", "")

        self.end_batch_update()

    def update_raw(self, payload: bytes, endpoint: int = 0) -> None:
        try:
            command_class = payload[0]
            LOGGER.debug(
                "%s - endpoint%s - update_raw - command class: 0x%02X: %s", self.prefix, endpoint, command_class, payload.hex()
            )

            match command_class:
                case ZwaveCommandClass.Basic:
                    self.parse_command_20(payload, endpoint)

                case ZwaveCommandClass.SwitchBinary:
                    self.parse_command_25(payload, endpoint)

                case ZwaveCommandClass.SwitchMultilevel:
                    self.parse_command_26(payload, endpoint)

                case ZwaveCommandClass.Meter:
                    if self._FIX_MULTICHANNEL_METER_ENDPOINT:
                        self.parse_command_32(payload, endpoint)

                case ZwaveCommandClass.MultiChannel:
                    if payload[1] == 0x0D:
                        source_endpoint = payload[2]
                        self.update_raw(payload[4:], source_endpoint)

                case ZwaveCommandClass.CentralScene:
                    self.parse_command_5b(payload, endpoint)

                case ZwaveCommandClass.ThermostatOperatingState:
                    self.parse_command_42(payload, endpoint)

                case ZwaveCommandClass.Alarm:
                    self.parse_command_71(payload, endpoint)

        except IndexError:
            LOGGER.debug("update_raw: invalid payload:%s", payload)

    def parse_command_5b(self, payload: bytes, endpoint: int) -> None:
        # Only Central Scene Notifications (0x03) arrive as raw frames; the supported key
        # attributes come pre-decoded from the panel via the central_scene_supported field.
        # Notification: [2]=sequence, [3]=properties (key attribute in bits 0-2), [4]=scene number
        if payload[1] != 0x03:
            return

        service = self.service_get(CentralSceneServiceZwave, endpoint)
        if not isinstance(service, CentralSceneServiceZwave):
            LOGGER.debug("%s - CentralScene notification on endpoint %s but no service", self.prefix, endpoint)
            return

        sequence = payload[2]
        key_attribute = payload[3] & 0x07
        scene_number = payload[4]

        if scene_number not in service.scenes:
            LOGGER.debug("%s - CentralScene notification for unknown scene %s", self.prefix, scene_number)
            return

        try:
            event = CENTRAL_SCENE_EVENT_NAME[CentralSceneKeyAttribute(key_attribute)]
        except ValueError:
            LOGGER.debug("%s - Unknown CentralScene key attribute: 0x%02X", self.prefix, key_attribute)
            return

        service.emit_scene_event(scene_number, event, sequence)

    def parse_command_71(self, payload: bytes, endpoint: int) -> None:
        # Notification Report (v3+): [1]=command (0x05 REPORT), [2]=V1 alarm type, [3]=V1 alarm level,
        # [4]=reserved, [5]=notification status, [6]=notification type, [7]=event,
        # [8]=properties (event parameters length in bits 0-4), [9..]=event parameters.
        # V1/V2 Alarm Reports are shorter and carry only manufacturer-specific values: ignored.
        if payload[1] != ZwaveNotificationCommand.REPORT or len(payload) < 9:
            return

        service = self.service_get(NotificationServiceZwave, endpoint)
        if not isinstance(service, NotificationServiceZwave):
            LOGGER.debug("%s - Notification report on endpoint %s but no service", self.prefix, endpoint)
            return

        notification_type = payload[6]
        event = payload[7]
        parameters_length = payload[8] & 0x1F
        event_parameters = payload[9 : 9 + parameters_length]

        if event == ZWAVE_NOTIFICATION_EVENT_UNKNOWN:
            return

        LOGGER.debug(
            "%s - Notification report: type 0x%02X, event 0x%02X, parameters %s",
            self.prefix,
            notification_type,
            event,
            event_parameters.hex(),
        )
        service.handle_event(notification_type, event, event_parameters)

    def parse_command_42(self, payload: bytes, endpoint: int) -> None:
        # Thermostat Operating State: [1]=command (0x03 REPORT), [2]=operating state (bits 0-3).
        if payload[1] != 0x03:
            return

        service = self.service_get(ThermostatServiceZwave, endpoint)
        if not isinstance(service, ThermostatServiceZwave):
            LOGGER.debug("%s - ThermostatOperatingState report on endpoint %s but no service", self.prefix, endpoint)
            return

        try:
            operating_state = ThermostatOperatingState(payload[2] & 0x0F)
        except ValueError:
            LOGGER.debug("%s - Unknown ThermostatOperatingState value: 0x%02X", self.prefix, payload[2])
            return

        hvac_action = service.ZWAVE_OPERATING_STATE_TO_QOLSYS_HVAC_ACTION.get(operating_state)
        LOGGER.debug(
            "%s - ThermostatOperatingState: %s -> %s",
            self.prefix,
            operating_state.name,
            hvac_action.name if hvac_action else None,
        )
        service.hvac_action = hvac_action

    def parse_command_20(self, payload: bytes, endpoint: int) -> None:
        command = payload[1]

        if command == 0x03:
            light_service = self.service_get(LightServiceZwave, endpoint)
            if isinstance(light_service, LightServiceZwave):
                if light_service.supports_level():
                    light_service.level = payload[2]
                light_service.is_on = payload[2] != 0

    def parse_command_26(self, payload: bytes, endpoint: int) -> None:
        command = payload[1]

        if command == 0x03:
            light_service = self.service_get(LightServiceZwave, endpoint)
            if isinstance(light_service, LightServiceZwave):
                light_service.level = payload[2]
                light_service.is_on = payload[2] != 0

            cover_service = self.service_get(CoverServiceZwave, endpoint)
            if isinstance(cover_service, CoverServiceZwave):
                cover_service.update_zwave_level(payload[2])

    def parse_command_25(self, payload: bytes, endpoint: int) -> None:
        command = payload[1]

        if command == 0x03:
            # Update Valve Service at specified endpoint
            valve_service = self.service_get(ValveServiceZwave, endpoint)
            if isinstance(valve_service, ValveServiceZwave):
                if payload[2] in (0x00, 0xFF):
                    valve_service.is_closed = payload[2] == 0xFF
                else:
                    LOGGER.warning("Unexpected Binary Switch value 0x%02X for node %s", payload[2], self.virtual_node_id)
                return

            # Update Siren Service at specified endpoint
            siren_service = self.service_get(SirenServiceZwave, endpoint)
            if isinstance(siren_service, SirenServiceZwave):
                if payload[2] == 0xFF:
                    siren_service._is_on = True
                elif payload[2] == 0x00:
                    siren_service._is_on = False
                else:
                    LOGGER.warning("Unexpected Binary Switch value 0x%02X for node %s", payload[2], self.virtual_node_id)
                return

            # Update Outlet Service at specified endpoint
            outlet_service = self.service_get(OutletServiceZwave, endpoint)
            if isinstance(outlet_service, OutletServiceZwave):
                outlet_service.is_on = payload[2] == 0xFF
                return

            # Update Light Service at specified endpoint
            light_service = self.service_get(LightServiceZwave, endpoint)
            if isinstance(light_service, LightServiceZwave):
                light_service.is_on = payload[2] == 0xFF
                return

            # No service found for this endpoint
            # Add new default outlet service (auto discovery)
            outlet_service = OutletServiceZwave(self, endpoint)
            outlet_service.is_on = payload[2] == 0xFF
            self.service_add(outlet_service)

    def parse_command_32(self, payload: bytes, endpoint: int) -> None:
        command = payload[1]

        # Process report
        if command == 0x02:
            props = payload[2]
            meter_type = props & 0x1F
            # rateType = (props & 0x60) >> 5
            size = payload[3] & 0x07
            scale_msb = (props & 0x80) >> 7
            scale_lsb = (payload[3] & 0x18) >> 3
            scale = (scale_msb << 2) | scale_lsb
            precision = (payload[3] & 0xE0) >> 5
            value = int.from_bytes(payload[4 : 4 + size], "big") / (10.0**precision)

            # Update Meter Service at specified endpoint
            meter_service = self.service_get(MeterServiceZwave, endpoint)
            if not isinstance(meter_service, MeterServiceZwave):
                LOGGER.error("%s - Received Meter Report for endpoint %s but no MeterService found", self.prefix, endpoint)
                return

            if meter_service.meter_type != meter_type:
                LOGGER.error(
                    "%s - Received Meter Report for meter type %s but MeterService has meter type %s",
                    self.prefix,
                    meter_type,
                    meter_service.meter_type,
                )
                return

            qolsys_scale = map_to_qolsys_meter_scale(QolsysMeterType(meter_type), scale)

            for meter in meter_service.meters:
                if meter.unit == qolsys_scale:
                    meter.value = value
                    return

    def update_automation_services(self) -> None:
        if len(self._services) > 1:
            LOGGER.debug("More than 1 one endpoint, failing back to raw zwave update")
            # Per-endpoint services (lights/switches) rely on raw per-endpoint reports,
            # so the aggregate extras parse is skipped for them. Device-level services
            # read node-wide fields (thermostat -> extras, battery -> node_battery_level_value)
            # and have no raw handler, so they must still be refreshed here or they freeze
            # at their construction-time state. (Status has its own node_status setter path.)
            for services_list in self._services.values():
                for service in services_list:
                    if isinstance(service, (ThermostatServiceZwave, BatteryServiceZwave, ValveServiceZwave)):
                        service.update_automation_service()
            return

        for endpoint, services_list in self._services.items():
            for service in services_list:
                service.update_automation_service()

    async def zwave_report(self) -> None:
        for endpoint, service_list in self.services.items():
            for service in service_list:
                if isinstance(service, LightServiceZwave):
                    if ZwaveCommandClass.SwitchBinary in self.command_class_list:
                        await self._controller.commands.zwave.switch_binary_get(self.virtual_node_id, str(service.endpoint))

                    if ZwaveCommandClass.SwitchMultilevel in self.command_class_list:
                        await self._controller.commands.zwave.switch_multilevel_get(
                            self.virtual_node_id, str(service.endpoint)
                        )

                if isinstance(service, LockServiceZwave):
                    if ZwaveCommandClass.DoorLock in self.command_class_list:
                        await self._controller.commands.zwave.doorlock_get(self.virtual_node_id, str(service.endpoint))

                if isinstance(service, ThermostatServiceZwave):
                    if ZwaveCommandClass.ThermostatMode in self.command_class_list:
                        await self.controller.commands.zwave.thermostat_mode_supported_get(
                            self.virtual_node_id, str(service.endpoint)
                        )
                        await self._controller.commands.zwave.thermostat_mode_get(self.virtual_node_id, str(service.endpoint))

                    if ZwaveCommandClass.ThermostatFanMode in self.command_class_list:
                        await self._controller.commands.zwave.thermostat_fan_mode_supported_get(
                            self.virtual_node_id, str(service.endpoint)
                        )

                        await self._controller.commands.zwave.thermostat_fan_mode_get(
                            self.virtual_node_id, str(service.endpoint)
                        )

                    if ZwaveCommandClass.ThermostatOperatingState in self.command_class_list:
                        await self._controller.commands.zwave.thermostat_operating_state_get(
                            self.virtual_node_id, str(service.endpoint)
                        )

                if isinstance(service, ValveServiceZwave):
                    if ZwaveCommandClass.SwitchBinary in self.command_class_list:
                        await self._controller.commands.zwave.switch_binary_get(self.virtual_node_id, str(service.endpoint))

                if isinstance(service, SirenServiceZwave):
                    if ZwaveCommandClass.SwitchBinary in self.command_class_list:
                        await self._controller.commands.zwave.switch_binary_get(self.virtual_node_id, str(service.endpoint))

                if isinstance(service, OutletServiceZwave):
                    if ZwaveCommandClass.SwitchBinary in self.command_class_list:
                        await self._controller.commands.zwave.switch_binary_get(self.virtual_node_id, str(service.endpoint))

                if isinstance(service, CoverServiceZwave):
                    if ZwaveCommandClass.BarrierOperator in self.command_class_list:
                        await self._controller.commands.zwave.barrier_operator_get(self.virtual_node_id, str(service.endpoint))
                    elif ZwaveCommandClass.SwitchMultilevel in self.command_class_list:
                        await self._controller.commands.zwave.switch_multilevel_get(
                            self.virtual_node_id, str(service.endpoint)
                        )

    def to_dict_zwave(self) -> dict[str, str]:
        return {
            "_id": self._id,
            "node_id": self._node_id,
            "node_name": self._node_name,
            "node_type": self._node_type,
            "node_status": self._node_status,
            "partition_id": self._partition_id,
            "node_secure_cmd_cls": self._node_secure_cmd_cls,
            "node_battery_level": self._node_battery_level,
            "node_battery_level_value": self._node_battery_level_value,
            "is_node_listening_node": self._is_node_listening_node,
            "basic_report_value": self._basic_report_value,
            "switch_multilevel_report_value": self._switch_multilevel_report_value,
            "basic_device_type": self._basic_device_type,
            "generic_device_type": self._generic_device_type,
            "specific_device_type": self._specific_device_type,
            "num_secure_command_class": self._num_secure_command_class,
            "secure_command_class": self._secure_command_class,
            "manufacture_id": self._manufacture_id,
            "product_type": self._product_type,
            "device_protocol": self._device_protocol,
            "paired_status": self._paired_status,
            "is_device_sleeping": self._is_device_sleeping,
            "is_device_hidden": self._is_device_hidden,
            "last_updated_date": self._last_updated_date,
            "command_class_list": self._command_class_list,
            "multisensor_capabilities": self._multisensor_capabilities,
            "notification_capabilities": self._notification_capabilities,
            "multi_channel_details": self._multi_channel_details,
            "endpoint": self._endpoint,
            "endpoint_details": self._endpoint_details,
            "meter_capabilities": self._meter_capabilities,
            "central_scene_supported": self._central_scene_supported,
        }

    # -----------------------------
    # properties + setters
    # -----------------------------

    @property
    def central_scene_supported(self) -> str:
        return self._central_scene_supported

    @central_scene_supported.setter
    def central_scene_supported(self, value: str) -> None:
        if self._central_scene_supported != value:
            self._central_scene_supported = value

            # Panel-decoded Central Scene support, keyed by scene number:
            # {"1":"Key Pressed 1 time,Key Released,Key Held Down,...", "2":"...", "3":"..."}
            try:
                scenes_dict = json.loads(value) if value else {}
            except json.JSONDecodeError:
                LOGGER.error("%s - Error parsing central_scene_supported: %s", self.prefix, value)
                return

            if not scenes_dict:
                return

            # Central Scene lives on the root device (endpoint 0); only one service per endpoint.
            endpoint = 0
            service = self.service_get(CentralSceneServiceZwave, endpoint)
            if service is None:
                self.service_add_central_scene_service(endpoint=endpoint)
                service = self.service_get(CentralSceneServiceZwave, endpoint)

            if isinstance(service, CentralSceneServiceZwave):
                for scene, names in scenes_dict.items():
                    service.set_supported(int(scene), self._central_scene_event_names(names))

    @property
    def notification_capabilities(self) -> str:
        return self._notification_capabilities

    @notification_capabilities.setter
    def notification_capabilities(self, value: str) -> None:
        if self._notification_capabilities == value:
            return
        self._notification_capabilities = value

        # Panel-decoded Notification support, keyed by endpoint then notification type:
        # {"ASSOCIATION_GROUPS":3,"TYPE":"PUSH","0":{"7":[2,3,11],"8":[1,5],"9":[4,5]}}
        try:
            capabilities = json.loads(value) if value else {}
        except json.JSONDecodeError:
            LOGGER.error("%s - Error parsing notification_capabilities: %s", self.prefix, value)
            return

        if not isinstance(capabilities, dict):
            return

        added = False
        for endpoint_key, types in capabilities.items():
            if not endpoint_key.isdigit() or not isinstance(types, dict):
                continue

            supported = {
                int(notification_type): [int(event) for event in events]
                for notification_type, events in types.items()
                if str(notification_type).isdigit() and isinstance(events, list)
            }

            endpoint = int(endpoint_key)
            service = self.service_get(NotificationServiceZwave, endpoint)
            if service is None:
                # Only add the service when it would expose a notification (not for e.g. Power Management only)
                if not any(
                    zwave_notification_kinds(notification_type, set(events)) for notification_type, events in supported.items()
                ):
                    LOGGER.debug("%s - endpoint %s: no supported notification type in %s", self.prefix, endpoint, types)
                    continue

                self.service_add_notification_service(endpoint=endpoint)
                service = self.service_get(NotificationServiceZwave, endpoint)
                added = True

            if isinstance(service, NotificationServiceZwave):
                for notification_type, events in supported.items():
                    service.set_zwave_supported(notification_type, events)

        if added:
            self._restore_notification_state()

    def _restore_notification_state(self) -> None:
        # Sensors only report on change: seed the state from the panel's event history.
        try:
            history = self._controller.panel.db.get_zwave_history(self._node_id)
        except AttributeError:
            return

        if not isinstance(history, list):
            return

        for service in self.service_get_protocol(NotificationServiceZwave):
            if isinstance(service, NotificationServiceZwave):
                service.restore_from_history(history)

    @staticmethod
    def _central_scene_event_names(names: str) -> list[str]:
        # Map the panel's key-attribute strings to friendly event names, dropping unknowns.
        events: list[str] = []
        for name in names.split(","):
            attribute = CENTRAL_SCENE_PANEL_KEY_ATTRIBUTE.get(name.strip())
            if attribute is not None:
                events.append(CENTRAL_SCENE_EVENT_NAME[attribute])
        return events

    @property
    def generic_device_type(self) -> ZwaveDeviceClass:
        # Read from the Z-Wave node table, like specific_device_type
        try:
            return ZwaveDeviceClass(int(self._generic_device_type))
        except (ValueError, TypeError):
            return ZwaveDeviceClass.Unknown

    @property
    def specific_device_type(self) -> int:
        try:
            return int(self._specific_device_type)
        except (ValueError, TypeError, json.JSONDecodeError):
            return 0

    @property
    def specific_device_type_name(self) -> str:
        device_class = DEVICE_CLASSES.get(self.generic_device_type.value, {})
        name = device_class.get("specific", {}).get(self.specific_device_type)
        if name is None:
            return f"Unknown (0x{self.specific_device_type:02X})"
        return str(name)

    @property
    def command_class_list(self) -> list[ZwaveCommandClass]:
        commands = []
        array = self._command_class_list.strip("[]").split(",")
        for command in array:
            try:
                commands.append(ZwaveCommandClass(int(command)))
            except (ValueError, TypeError):
                continue
        return commands

    @command_class_list.setter
    def command_class_list(self, value: str) -> None:
        if self._command_class_list != value:
            self._command_class_list = value

    @property
    def secure_command_class_list(self) -> list[ZwaveCommandClass]:
        commands = []
        array = self._node_secure_cmd_cls.strip("[]").split(",")
        for command in array:
            try:
                commands.append(ZwaveCommandClass(int(command)))
            except (ValueError, TypeError):
                continue
        return commands

    @property
    def multisensor_capabilities(self) -> str:
        return self._multisensor_capabilities

    @multisensor_capabilities.setter
    def multisensor_capabilities(self, value: str) -> None:
        if self._multisensor_capabilities != value:
            self._multisensor_capabilities = value

            # Update Sensor Service
            try:
                sensors_dict = json.loads(value)
                for endpoint, values in sensors_dict.items():
                    service = self.service_get(SensorService, int(endpoint))
                    if not service:
                        service = SensorServiceZwave(self, int(endpoint))
                        self.service_add(service)

                    if isinstance(service, SensorServiceZwave):
                        service.update_zwave_service(values)

            except json.JSONDecodeError:
                LOGGER.error("%s - Error parsing multilevelsensor_capabilities:%s", self.prefix)
                return

    @property
    def meter_capabilities(self) -> str:
        return self._meter_capabilities

    @meter_capabilities.setter
    def meter_capabilities(self, value: str) -> None:
        # Do not update meters if FIX_MULTICHANNEL_METER_ENDPOINT is enabled
        if self._FIX_MULTICHANNEL_METER_ENDPOINT:
            return

        if self._meter_capabilities != value:
            self._meter_capabilities = value

            # Update Meter Service
            try:
                meters_dict = json.loads(value)
                if len(meters_dict.keys()) > 1 and not self._FIX_MULTICHANNEL_METER_ENDPOINT:
                    self._FIX_MULTICHANNEL_METER_ENDPOINT = True
                    LOGGER.debug(
                        "%s - Multiple meter endpoints detected, enabling FIX_MULTICHANNEL_METER_ENDPOINT", self.prefix
                    )

                for endpoint, values in meters_dict.items():
                    service = self.service_get(MeterService, int(endpoint))
                    if not service:
                        service = MeterServiceZwave(self, int(endpoint))
                        self.service_add(service)

                    if isinstance(service, MeterServiceZwave):
                        service.update_zwave_service(values, not self._FIX_MULTICHANNEL_METER_ENDPOINT)

            except json.JSONDecodeError:
                LOGGER.error("%s - Error parsing meter_capabilities:%s", self.prefix)
                return

    @property
    def multi_channel_details(self) -> str:
        return self._multi_channel_details

    @multi_channel_details.setter
    def multi_channel_details(self, value: str) -> None:
        # parse endpoint dict and add new services
        if self._multi_channel_details != value:
            self._multi_channel_details = value

            try:
                details: dict[str, int | list[int]] = json.loads(value) if isinstance(value, str) and value.strip() else {}
            except json.JSONDecodeError:
                details = {}

            if not isinstance(details, dict):
                details = {}

            endpoints: dict[int, list[int]] = {int(k): v for k, v in details.items() if k.isdigit() and isinstance(v, list)}

            for ep, command_classes in sorted(endpoints.items()):
                if ZwaveCommandClass.SwitchMultilevel in command_classes:
                    # Endpoints with a panel cover (Shade) keep their cover
                    if self.service_get(LightServiceZwave, ep) is None and self.service_get(CoverServiceZwave, ep) is None:
                        self.service_add_light_service(endpoint=ep)

                if ZwaveCommandClass.SwitchBinary in command_classes:
                    # check if a service is already regisrered with pannel
                    if (
                        self.service_get(ValveServiceZwave, ep) is None
                        and self.service_get(LightServiceZwave, ep) is None
                        and self.service_get(CoverServiceZwave, ep) is None
                        and self.service_get(SirenServiceZwave, ep) is None
                        and self.service_get(OutletServiceZwave, ep) is None
                    ):
                        # Add new Binary switch
                        self.service_add_outlet_service(endpoint=ep)

                if ZwaveCommandClass.CentralScene in command_classes:
                    # Add central scene service; discovery is sent later in zwave_report
                    if self.service_get(CentralSceneServiceZwave, ep) is None:
                        self.service_add_central_scene_service(endpoint=ep)

    @property
    def node_status(self) -> str:
        return self._node_status

    @node_status.setter
    def node_status(self, value: str) -> None:
        if self._node_status != value:
            self._node_status = value
            for service in self.service_get_protocol(StatusServiceZwave):
                if isinstance(service, StatusServiceZwave):
                    service.update_automation_service()
