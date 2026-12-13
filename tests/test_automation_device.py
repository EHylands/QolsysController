"""Tests for the automation device hierarchy.

Covers the base ``QolsysAutomationDevice`` (service registry + the endpoint
guard) and the ``ADC``, ``Z-Wave`` and ``Zigbee`` subclasses.

Regression focus: ``int(self.end_point)`` used to raise ``ValueError`` when
``end_point`` was an empty string, silently dropping services on ADC devices
(no endpoint) and crashing the Z-Wave constructor for devices discovered
outside the automation content provider (empty ``dev_dict``).
"""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import AsyncMock, MagicMock

from qolsys_controller.automation.device import QolsysAutomationDevice
from qolsys_controller.automation.service_central_scene import CentralSceneService
from qolsys_controller.automation_adc.device import QolsysAutomationDeviceADC
from qolsys_controller.automation_adc.service_cover import CoverServiceADC
from qolsys_controller.automation_adc.service_light import LightServiceADC
from qolsys_controller.automation_adc.service_status import StatusServiceADC
from qolsys_controller.automation_zigbee.device import QolsysAutomationDeviceZigbee
from qolsys_controller.automation_zigbee.service_battery import BatteryServiceZigbee
from qolsys_controller.automation_zigbee.service_status import StatusServiceZigbee
from qolsys_controller.automation_zwave.device import QolsysAutomationDeviceZwave
from qolsys_controller.automation_zwave.service_battery import BatteryServiceZwave
from qolsys_controller.automation_zwave.service_central_scene import CentralSceneServiceZwave
from qolsys_controller.automation_zwave.service_cover import CoverServiceZwave
from qolsys_controller.automation_zwave.service_light import LightServiceZwave
from qolsys_controller.automation_zwave.service_outlet import OutletServiceZwave
from qolsys_controller.automation_zwave.service_status import StatusServiceZwave
from qolsys_controller.automation_zwave.service_thermostat import ThermostatServiceZwave
from qolsys_controller.enum_qolsys import AutomationDeviceProtocol, QolsysHvacAction, QolsysNotification
from qolsys_controller.enum_zwave import ThermostatOperatingState, ZwaveCommandClass


class _Device(QolsysAutomationDevice):
    """Minimal concrete device used to exercise base-class behavior."""


def _make_base_device(**dev: str) -> _Device:
    dev_dict: dict[str, str] = {"virtual_node_id": "5", "protocol": "Z-Wave"}
    dev_dict.update(dev)
    return _Device(MagicMock(), dev_dict)


def _adc_func(
    func_id: int,
    func_name: str,
    func_type: int,
    func_state: int = 0,
    local_control: int = 2,
) -> dict[str, object]:
    return {
        "vdFuncId": func_id,
        "vdFuncLocalControl": local_control,
        "vdFuncName": func_name,
        "vdFuncType": func_type,
        "vdFuncState": func_state,
        "vdFuncBackendTimestamp": "ts",
    }


def _make_adc_device(func_list: list[dict[str, object]] | None = None, device_id: str = "42") -> QolsysAutomationDeviceADC:
    adc_dict: dict[str, str] = {"device_id": device_id, "name": "Garage"}
    if func_list is not None:
        adc_dict["func_list"] = json.dumps(func_list)
    return QolsysAutomationDeviceADC(MagicMock(), adc_dict)


class TestServiceRegistry:
    def test_add_and_get_roundtrip(self) -> None:
        device = _make_base_device()
        device.service_add_status_service(endpoint=0)
        assert device.service_get(StatusServiceZwave, 0) is not None

    def test_duplicate_service_rejected(self) -> None:
        device = _make_base_device()
        device.service_add_status_service(endpoint=0)
        device.service_add_status_service(endpoint=0)
        assert len(device.services[0]) == 1

    def test_unknown_service_not_added(self) -> None:
        device = _make_base_device()
        device.service_add(MagicMock())  # not one of the known service types
        assert device.services == {}

    def test_get_returns_none_when_absent(self) -> None:
        device = _make_base_device()
        assert device.service_get(StatusServiceZwave, 0) is None


class TestProtocolProperty:
    def test_known_protocol(self) -> None:
        device = _make_base_device(protocol="Zigbee")
        assert device.protocol is AutomationDeviceProtocol.ZIGBEE

    def test_unknown_protocol_falls_back(self) -> None:
        device = _make_base_device(protocol="carrier-pigeon")
        assert device.protocol is AutomationDeviceProtocol.UNKNOWN


class TestUpdateAutomationDevice:
    def test_wrong_node_ignored(self) -> None:
        device = _make_base_device(virtual_node_id="5", device_name="Kitchen")
        device.update_automation_device({"virtual_node_id": "99", "device_name": "Hacked"})
        assert device.device_name == "Kitchen"

    def test_applies_fields(self) -> None:
        device = _make_base_device(virtual_node_id="5", device_name="Kitchen", status="off")
        device.update_automation_device({"virtual_node_id": "5", "device_name": "Hallway", "status": "on"})
        assert device.device_name == "Hallway"
        assert device.status == "on"


class TestEndpointGuard:
    """Regression tests for the empty/non-numeric ``end_point`` guard."""

    def test_service_added_when_endpoint_empty(self) -> None:
        # ADC devices have no end_point; the cover service must still be added.
        device = _make_base_device(protocol="ADC", end_point="")
        device.service_add_cover_service(endpoint=1)
        assert device.service_get(CoverServiceADC, 1) is not None

    def test_not_main_endpoint_when_endpoint_empty(self) -> None:
        device = _make_base_device(protocol="Z-Wave", end_point="")
        device.service_add_status_service(endpoint=0)
        service = device.service_get(StatusServiceZwave, 0)
        assert service is not None
        assert service.is_main_endpoint_service is False

    def test_main_endpoint_when_endpoint_matches(self) -> None:
        device = _make_base_device(protocol="Z-Wave", end_point="0")
        device.service_add_status_service(endpoint=0)
        service = device.service_get(StatusServiceZwave, 0)
        assert service is not None
        assert service.is_main_endpoint_service is True

    def test_init_dispatch_non_numeric_endpoint_does_not_raise(self) -> None:
        # Constructor dispatch for "Light" must not raise on an empty end_point.
        device = _make_base_device(protocol="Z-Wave", device_type="Light", end_point="")
        assert device.service_get(LightServiceZwave, 0) is not None


class TestADCDevice:
    def test_garage_door_adds_cover_service(self) -> None:
        device = _make_adc_device([_adc_func(1, "Open/Close", 1)])
        assert device.service_get(CoverServiceADC, 1) is not None

    def test_light_adds_light_service(self) -> None:
        device = _make_adc_device([_adc_func(2, "Off/On", 3)])
        assert device.service_get(LightServiceADC, 2) is not None

    def test_malfunction_adds_status_service(self) -> None:
        device = _make_adc_device([_adc_func(3, "Malfunction", 10)])
        assert device.service_get(StatusServiceADC, 3) is not None

    def test_invalid_func_entry_skipped_others_added(self) -> None:
        # A bogus vdFuncName raises inside the loop; the valid entry still lands.
        device = _make_adc_device(
            [
                _adc_func(1, "Open/Close", 1),
                _adc_func(2, "Bogus-Name", 1),
            ]
        )
        assert device.service_get(CoverServiceADC, 1) is not None
        assert device.service_get(CoverServiceADC, 2) is None

    def test_empty_func_list_adds_no_services(self) -> None:
        device = _make_adc_device()
        assert device.services == {}

    def test_protocol_is_adc(self) -> None:
        device = _make_adc_device()
        assert device.protocol is AutomationDeviceProtocol.ADC

    def test_update_wrong_node_ignored(self) -> None:
        device = _make_adc_device(device_id="42")
        device.update_adc_device({"device_id": "999", "name": "Hacked"})
        assert device.device_name == "Garage"

    def test_update_applies_name(self) -> None:
        device = _make_adc_device(device_id="42")
        device.update_adc_device({"device_id": "42", "name": "Shed Door"})
        assert device.device_name == "Shed Door"

    def test_func_list_stored_in_to_dict(self) -> None:
        func_list = [_adc_func(1, "Open/Close", 1)]
        device = _make_adc_device(func_list)
        assert json.loads(device.to_dict_adc()["func_list"]) == func_list


class TestZigbeeDevice:
    def _make(self, **dev: str) -> QolsysAutomationDeviceZigbee:
        dev_dict: dict[str, str] = {"virtual_node_id": "7", "protocol": "Zigbee", "device_name": "ZbSensor"}
        dev_dict.update(dev)
        return QolsysAutomationDeviceZigbee(MagicMock(), dev_dict)

    def test_base_services_added(self) -> None:
        device = self._make()
        assert device.service_get(StatusServiceZigbee, 0) is not None
        assert device.service_get(BatteryServiceZigbee, 0) is not None

    def test_protocol_is_zigbee(self) -> None:
        assert self._make().protocol is AutomationDeviceProtocol.ZIGBEE


class TestZwaveDevice:
    def _make(
        self,
        zwave: dict[str, str] | None = None,
        dev: dict[str, str] | None = None,
        controller: MagicMock | None = None,
    ) -> QolsysAutomationDeviceZwave:
        return QolsysAutomationDeviceZwave(controller or MagicMock(), zwave or {"node_id": "8"}, dev or {})

    def test_empty_dev_dict_does_not_raise(self) -> None:
        # panel.py builds Z-Wave devices with an empty dev_dict (no end_point).
        device = self._make()
        assert device.service_get(StatusServiceZwave, 0) is not None
        assert device.service_get(BatteryServiceZwave, 0) is not None

    def test_numeric_endpoint_marks_main_service(self) -> None:
        device = self._make(dev={"virtual_node_id": "9", "end_point": "0"})
        service = device.service_get(StatusServiceZwave, 0)
        assert service is not None
        assert service.is_main_endpoint_service is True

    def test_protocol_is_zwave(self) -> None:
        assert self._make().protocol is AutomationDeviceProtocol.ZWAVE

    def test_command_class_list_parsing(self) -> None:
        token = int(ZwaveCommandClass.SwitchBinary)
        device = self._make(zwave={"node_id": "8", "command_class_list": f"[{token},not-a-number]"})
        # Valid tokens parse; garbage tokens are skipped rather than raising.
        assert ZwaveCommandClass.SwitchBinary in device.command_class_list

    def test_specific_device_type_name(self) -> None:
        device = self._make(
            zwave={"node_id": "8", "generic_device_type": "17", "specific_device_type": "6"},
            dev={"virtual_node_id": "8"},
        )
        assert device.specific_device_type_name == "Motor Control Class B"

    def test_specific_device_type_name_not_listed(self) -> None:
        device = self._make(
            zwave={"node_id": "8", "generic_device_type": "17", "specific_device_type": "99"},
            dev={"virtual_node_id": "8"},
        )
        assert device.specific_device_type_name == "Unknown (0x63)"

    def test_specific_device_type_name_unknown_generic(self) -> None:
        device = self._make(zwave={"node_id": "8", "specific_device_type": "6"}, dev={"virtual_node_id": "8"})
        assert device.specific_device_type_name == "Unknown (0x06)"

    def test_light_converted_to_cover_on_endpoint_without_other_services(self) -> None:
        # Regression: deleting an endpoint's only service removed its key from _services
        # mid-iteration and raised "dictionary keys changed during iteration".
        multilevel = int(ZwaveCommandClass.SwitchMultilevel)
        device = self._make(
            zwave={
                "node_id": "8",
                "generic_device_type": "17",
                "specific_device_type": "6",
                "command_class_list": f"[{multilevel}]",
                "multi_channel_details": json.dumps({"1": [multilevel], "2": [multilevel]}),
            },
            dev={"virtual_node_id": "8", "end_point": "0"},
        )
        for endpoint in (1, 2):
            assert device.service_get(LightServiceZwave, endpoint) is None
            assert isinstance(device.service_get(CoverServiceZwave, endpoint), CoverServiceZwave)

    def test_dimmer_not_converted_to_cover(self) -> None:
        # Only Motor Control specific types (0x05-0x07) are covers; a Multilevel Power Switch stays a light.
        multilevel = int(ZwaveCommandClass.SwitchMultilevel)
        device = self._make(
            zwave={
                "node_id": "8",
                "generic_device_type": "17",
                "specific_device_type": "1",
                "command_class_list": f"[{multilevel}]",
                "multi_channel_details": json.dumps({"1": [multilevel]}),
            },
            dev={"virtual_node_id": "8", "end_point": "0"},
        )
        assert isinstance(device.service_get(LightServiceZwave, 1), LightServiceZwave)
        assert device.service_get(CoverServiceZwave, 1) is None

    def test_motor_control_specific_type_needs_multilevel_generic_type(self) -> None:
        # Specific type 0x06 under Binary Switch (0x10) is "Valve Open/Close", not a motor.
        multilevel = int(ZwaveCommandClass.SwitchMultilevel)
        device = self._make(
            zwave={
                "node_id": "8",
                "generic_device_type": "16",
                "specific_device_type": "6",
                "command_class_list": f"[{multilevel}]",
                "multi_channel_details": json.dumps({"1": [multilevel]}),
            },
            dev={"virtual_node_id": "8", "end_point": "0"},
        )
        assert isinstance(device.service_get(LightServiceZwave, 1), LightServiceZwave)
        assert device.service_get(CoverServiceZwave, 1) is None

    def _make_shutter(self, controller: MagicMock | None = None) -> QolsysAutomationDeviceZwave:
        multilevel = int(ZwaveCommandClass.SwitchMultilevel)
        return self._make(
            controller=controller,
            zwave={
                "node_id": "8",
                "generic_device_type": "17",
                "specific_device_type": "6",
                "command_class_list": f"[{multilevel}]",
                "multi_channel_details": json.dumps({"1": [multilevel]}),
            },
            dev={"virtual_node_id": "8", "end_point": "0"},
        )

    def test_multi_channel_update_keeps_converted_cover(self) -> None:
        # Regression: a later multi_channel_details update re-added a light (SwitchMultilevel) and
        # an outlet (SwitchBinary) on an endpoint that had already been converted to a cover.
        device = self._make_shutter()
        multilevel = int(ZwaveCommandClass.SwitchMultilevel)
        binary = int(ZwaveCommandClass.SwitchBinary)
        device.update_zwave_device({"multi_channel_details": json.dumps({"1": [multilevel, binary]})})
        assert isinstance(device.service_get(CoverServiceZwave, 1), CoverServiceZwave)
        assert device.service_get(LightServiceZwave, 1) is None
        assert device.service_get(OutletServiceZwave, 1) is None

    def test_switch_multilevel_report_updates_cover(self) -> None:
        device = self._make_shutter()
        device.update_raw(bytes([0x26, 0x03, 0x32]), endpoint=1)
        cover = device.service_get(CoverServiceZwave, 1)
        assert cover is not None
        assert cover.current_position == 0x32
        assert cover.is_closed is False

        device.update_raw(bytes([0x26, 0x03, 0x00]), endpoint=1)
        assert cover.current_position == 0
        assert cover.is_closed is True

    async def test_zwave_report_polls_multilevel_cover_level(self) -> None:
        controller = MagicMock()
        zwave = controller.commands.zwave
        zwave.switch_multilevel_get = AsyncMock()
        zwave.barrier_operator_get = AsyncMock()
        device = self._make_shutter(controller)
        await device.zwave_report()
        zwave.switch_multilevel_get.assert_awaited_once_with("8", "1")
        zwave.barrier_operator_get.assert_not_awaited()

    async def test_zwave_report_polls_garage_door_barrier_only(self) -> None:
        controller = MagicMock()
        zwave = controller.commands.zwave
        zwave.switch_multilevel_get = AsyncMock()
        zwave.barrier_operator_get = AsyncMock()
        device = self._make(
            zwave={"node_id": "8", "command_class_list": f"[{int(ZwaveCommandClass.BarrierOperator)}]"},
            dev={"virtual_node_id": "8", "end_point": "0", "device_type": "Garage Door", "protocol": "Z-Wave"},
            controller=controller,
        )
        await device.zwave_report()
        zwave.barrier_operator_get.assert_awaited_once_with("8", "0")
        zwave.switch_multilevel_get.assert_not_awaited()

    def test_panel_update_does_not_overwrite_single_endpoint_cover_state(self) -> None:
        # Regression: the panel reports the shutter as a light ("Off"), and the base cover
        # update compared that to "closed", flipping is_closed back to False after a level-0 report.
        device = self._make(
            zwave={
                "node_id": "8",
                "generic_device_type": "17",
                "specific_device_type": "6",
                "command_class_list": f"[{int(ZwaveCommandClass.SwitchMultilevel)}]",
            },
            dev={
                "virtual_node_id": "8",
                "end_point": "0",
                "device_type": "Light",
                "protocol": "Z-Wave",
                "status": "Off",
            },
        )
        cover = device.service_get(CoverServiceZwave, 0)
        assert cover is not None

        device.update_raw(bytes.fromhex("2603000000"), endpoint=0)
        device.update_automation_device({"virtual_node_id": "8", "status": "Off"})
        assert cover.current_position == 0
        assert cover.is_closed is True

    def test_single_endpoint_cover_reads_panel_state_at_creation(self) -> None:
        device = self._make(
            zwave={
                "node_id": "8",
                "generic_device_type": "17",
                "specific_device_type": "6",
                "command_class_list": f"[{int(ZwaveCommandClass.SwitchMultilevel)}]",
            },
            dev={
                "virtual_node_id": "8",
                "end_point": "0",
                "device_type": "Light",
                "protocol": "Z-Wave",
                "status": "On",
                "extras": json.dumps({"LEVEL": "60"}),
            },
        )
        cover = device.service_get(CoverServiceZwave, 0)
        assert cover is not None
        assert cover.current_position == 60
        assert cover.is_closed is False

    def test_basic_report_ignored_by_cover(self) -> None:
        device = self._make_shutter()
        device.update_raw(bytes([0x20, 0x03, 0x14]), endpoint=1)
        cover = device.service_get(CoverServiceZwave, 1)
        assert cover is not None
        assert cover.current_position is None


class TestCentralScene:
    """CentralScene: the service is added from multi_channel_details; scenes are discovered
    from the panel-pushed central_scene_supported field (no active query in zwave_report)."""

    _CS = int(ZwaveCommandClass.CentralScene)

    def _make_zwave(
        self,
        endpoint_command_classes: dict[int, list[int]],
        command_class_list: str | None = None,
    ) -> tuple[QolsysAutomationDeviceZwave, MagicMock]:
        controller = MagicMock()
        controller.commands.zwave.central_scene_supported_get = AsyncMock(return_value={})
        zwave_dict = {
            "node_id": "8",
            "multi_channel_details": json.dumps({str(ep): cc for ep, cc in endpoint_command_classes.items()}),
            "command_class_list": command_class_list if command_class_list is not None else f"[{self._CS}]",
        }
        device = QolsysAutomationDeviceZwave(controller, zwave_dict, {"virtual_node_id": "8", "end_point": "0"})
        return device, controller

    def test_setter_adds_service_synchronously(self) -> None:
        device, controller = self._make_zwave({1: [self._CS]})
        assert isinstance(device.service_get(CentralSceneService, 1), CentralSceneServiceZwave)
        # The setter must not fire the async command (would leak a coroutine).
        controller.commands.zwave.central_scene_supported_get.assert_not_awaited()

    def test_setter_no_service_without_central_scene(self) -> None:
        device, _ = self._make_zwave({1: [int(ZwaveCommandClass.SwitchMultilevel)]}, command_class_list="[]")
        assert device.service_get(CentralSceneService, 0) is None
        assert device.service_get(CentralSceneService, 1) is None

    def _make_zwave_supported(self, central_scene_supported: dict[str, str]) -> QolsysAutomationDeviceZwave:
        controller = MagicMock()
        controller.commands.zwave.central_scene_supported_get = AsyncMock(return_value={})
        zwave_dict = {"node_id": "74", "central_scene_supported": json.dumps(central_scene_supported)}
        return QolsysAutomationDeviceZwave(controller, zwave_dict, {"virtual_node_id": "74", "end_point": "0"})

    def test_central_scene_supported_creates_root_service_and_scenes(self) -> None:
        # Panel-decoded support field (keyed by scene) creates the root (endpoint 0) service.
        device = self._make_zwave_supported(
            {
                "1": "Key Pressed 1 time,Key Released,Key Held Down,Key Pressed 2 times",
                "2": "Key Pressed 1 time",
            }
        )
        service = device.service_get(CentralSceneService, 0)
        assert isinstance(service, CentralSceneServiceZwave)
        assert service.scenes[1].supported == ["single_tap", "release", "hold", "double_tap"]
        assert service.scenes[2].supported == ["single_tap"]

    def test_central_scene_supported_maps_all_panel_strings(self) -> None:
        device = self._make_zwave_supported(
            {
                "1": "Key Pressed 1 time,Key Pressed 2 times,Key Pressed 3 times,"
                "Key Pressed 4 times,Key Pressed 5 times,Key Held Down,Key Released",
            }
        )
        service = device.service_get(CentralSceneService, 0)
        assert service is not None
        assert service.scenes[1].supported == [
            "single_tap",
            "double_tap",
            "triple_tap",
            "quadruple_tap",
            "quintuple_tap",
            "hold",
            "release",
        ]

    def test_central_scene_supported_unknown_string_dropped(self) -> None:
        device = self._make_zwave_supported({"1": "Key Pressed 1 time,Bogus Attribute"})
        service = device.service_get(CentralSceneService, 0)
        assert service is not None
        assert service.scenes[1].supported == ["single_tap"]

    def test_central_scene_supported_empty_dict_adds_no_service(self) -> None:
        # A service is only added when the dictionary contains at least one scene.
        device = self._make_zwave_supported({})
        assert device.service_get(CentralSceneService, 0) is None

    def test_central_scene_supported_invalid_json_does_not_raise(self) -> None:
        device = self._make_zwave_supported({})  # baseline device
        device.central_scene_supported = "{not json"
        assert device.service_get(CentralSceneService, 0) is None

    def test_central_scene_supported_via_update(self) -> None:
        device = self._make_zwave_supported({})
        device.update_zwave_device({"central_scene_supported": json.dumps({"1": "Key Pressed 1 time"})})
        service = device.service_get(CentralSceneService, 0)
        assert isinstance(service, CentralSceneServiceZwave)
        assert service.scenes[1].supported == ["single_tap"]

    def test_setter_does_not_duplicate(self) -> None:
        device, _ = self._make_zwave({1: [self._CS]})
        device.multi_channel_details = json.dumps({"1": [self._CS], "2": [self._CS]})
        assert len(device.services[1]) == 1

    def test_base_device_add_central_scene_zwave(self) -> None:
        device = _make_base_device(protocol="Z-Wave")
        device.service_add_central_scene_service(endpoint=0)
        assert isinstance(device.service_get(CentralSceneService, 0), CentralSceneServiceZwave)

    def test_base_device_add_central_scene_non_zwave_is_noop(self) -> None:
        device = _make_base_device(protocol="ADC")
        device.service_add_central_scene_service(endpoint=0)
        assert device.service_get(CentralSceneService, 0) is None


class TestCentralSceneEvents:
    """Stateless scene events (single_tap, double_tap, hold, release, ...)."""

    _CS = int(ZwaveCommandClass.CentralScene)

    def _make_zwave_with_service(self) -> tuple[QolsysAutomationDeviceZwave, list[dict[str, Any]]]:
        controller = MagicMock()
        controller.commands.zwave.central_scene_supported_get = AsyncMock(return_value={})
        # Scenes 1-3 are known from the panel-decoded support field (root endpoint 0).
        supported = {
            "1": "Key Pressed 1 time,Key Released,Key Held Down,Key Pressed 2 times,Key Pressed 3 times",
            "2": "Key Pressed 1 time,Key Held Down,Key Pressed 2 times",
            "3": "Key Pressed 1 time",
        }
        zwave_dict = {
            "node_id": "8",
            "command_class_list": f"[{self._CS}]",
            "central_scene_supported": json.dumps(supported),
        }
        device = QolsysAutomationDeviceZwave(controller, zwave_dict, {"virtual_node_id": "8", "end_point": "0"})
        events: list[dict[str, Any]] = []
        device.register(QolsysNotification.AUTOMATION_CENTRAL_SCENE_EVENT, lambda e: events.append(e.data))
        return device, events

    def _report(self, sequence: int, key_attribute: int, scene: int) -> bytes:
        return bytes([self._CS, 0x03, sequence, key_attribute, scene])

    def test_emit_scene_event_notifies(self) -> None:
        device = _make_base_device(protocol="Z-Wave")
        device.service_add_central_scene_service(endpoint=0)
        service = device.service_get(CentralSceneService, 0)
        assert service is not None
        service.set_supported(1, ["single_tap"])  # scene must be discovered first

        events: list[dict[str, Any]] = []
        device.register(QolsysNotification.AUTOMATION_CENTRAL_SCENE_EVENT, lambda e: events.append(e.data))
        service.emit_scene_event(1, "single_tap", sequence=5)

        assert len(events) == 1
        assert events[0]["event"] == "single_tap"
        assert events[0]["scene_number"] == 1
        assert events[0]["endpoint"] == 0
        assert service.scenes[1].last_event == "single_tap"

    def test_emit_ignores_unknown_scene(self) -> None:
        device = _make_base_device(protocol="Z-Wave")
        device.service_add_central_scene_service(endpoint=0)
        service = device.service_get(CentralSceneService, 0)
        assert service is not None

        events: list[dict[str, Any]] = []
        device.register(QolsysNotification.AUTOMATION_CENTRAL_SCENE_EVENT, lambda e: events.append(e.data))
        service.emit_scene_event(1, "single_tap", sequence=5)  # scene never discovered
        assert events == []

    def test_emit_dedupes_same_sequence(self) -> None:
        device = _make_base_device(protocol="Z-Wave")
        device.service_add_central_scene_service(endpoint=0)
        service = device.service_get(CentralSceneService, 0)
        assert service is not None
        service.set_supported(1, ["single_tap"])  # scene must be discovered first

        events: list[dict[str, Any]] = []
        device.register(QolsysNotification.AUTOMATION_CENTRAL_SCENE_EVENT, lambda e: events.append(e.data))
        service.emit_scene_event(1, "single_tap", sequence=5)
        service.emit_scene_event(1, "single_tap", sequence=5)  # duplicate RF frame
        service.emit_scene_event(1, "single_tap", sequence=6)  # new press

        assert len(events) == 2

    def test_update_raw_fires_event(self) -> None:
        device, events = self._make_zwave_with_service()
        device.update_raw(self._report(sequence=1, key_attribute=0x03, scene=2), endpoint=0)
        assert len(events) == 1
        assert events[0]["event"] == "double_tap"
        assert events[0]["scene_number"] == 2

    def test_update_raw_maps_key_attributes(self) -> None:
        device, events = self._make_zwave_with_service()
        expected = {0x00: "single_tap", 0x01: "release", 0x02: "hold", 0x03: "double_tap", 0x04: "triple_tap"}
        for seq, key in enumerate(expected):
            device.update_raw(self._report(sequence=seq, key_attribute=key, scene=1), endpoint=0)
        assert [e["event"] for e in events] == list(expected.values())

    def test_update_raw_no_service_no_event(self) -> None:
        device, events = self._make_zwave_with_service()
        # endpoint 5 has no CentralScene service
        device.update_raw(self._report(sequence=1, key_attribute=0x00, scene=1), endpoint=5)
        assert events == []

    def test_update_raw_unknown_scene_dropped(self) -> None:
        # A press for a scene that is not in the service (not in central_scene_supported) is ignored.
        device, events = self._make_zwave_with_service()
        device.update_raw(self._report(sequence=1, key_attribute=0x00, scene=9), endpoint=0)
        assert events == []

    def test_update_raw_unknown_key_attribute_ignored(self) -> None:
        device, events = self._make_zwave_with_service()
        device.update_raw(self._report(sequence=1, key_attribute=0x07, scene=1), endpoint=0)
        assert events == []


class TestThermostatOperatingState:
    """Thermostat Operating State (0x42) report -> hvac_action on the thermostat service."""

    _TOS = int(ZwaveCommandClass.ThermostatOperatingState)

    def _make_zwave_with_thermostat(self) -> QolsysAutomationDeviceZwave:
        device = QolsysAutomationDeviceZwave(MagicMock(), {"node_id": "8"}, {"virtual_node_id": "8", "end_point": "0"})
        device.service_add_thermostat_service(endpoint=0)
        return device

    def _report(self, operating_state: int) -> bytes:
        # [command class, REPORT (0x03), operating state]
        return bytes([self._TOS, 0x03, operating_state])

    def test_report_sets_hvac_action(self) -> None:
        device = self._make_zwave_with_thermostat()
        device.update_raw(self._report(ThermostatOperatingState.COOLING), endpoint=0)
        service = device.service_get(ThermostatServiceZwave, 0)
        assert service is not None
        assert service.hvac_action == QolsysHvacAction.COOLING

    def test_report_idle(self) -> None:
        device = self._make_zwave_with_thermostat()
        device.update_raw(self._report(ThermostatOperatingState.IDLE), endpoint=0)
        service = device.service_get(ThermostatServiceZwave, 0)
        assert service is not None
        assert service.hvac_action == QolsysHvacAction.IDLE

    def test_report_ignores_reserved_bits(self) -> None:
        # Operating state lives in bits 0-3; upper bits are reserved and must be masked off.
        device = self._make_zwave_with_thermostat()
        device.update_raw(self._report(0xF0 | ThermostatOperatingState.HEATING), endpoint=0)
        service = device.service_get(ThermostatServiceZwave, 0)
        assert service is not None
        assert service.hvac_action == QolsysHvacAction.HEATING

    def test_non_report_command_ignored(self) -> None:
        # A GET (0x02) echo must not change state.
        device = self._make_zwave_with_thermostat()
        device.update_raw(bytes([self._TOS, 0x02]), endpoint=0)
        service = device.service_get(ThermostatServiceZwave, 0)
        assert service is not None
        assert service._hvac_action is None

    def test_unknown_operating_state_dropped(self) -> None:
        device = self._make_zwave_with_thermostat()
        device.update_raw(self._report(0x0C), endpoint=0)  # 0x0C has no enum member
        service = device.service_get(ThermostatServiceZwave, 0)
        assert service is not None
        assert service._hvac_action is None

    def test_report_without_service_does_not_raise(self) -> None:
        device = self._make_zwave_with_thermostat()
        # endpoint 5 has no thermostat service -> handled gracefully
        device.update_raw(self._report(ThermostatOperatingState.HEATING), endpoint=5)
