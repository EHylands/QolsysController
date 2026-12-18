"""Tests for Z-Wave Notification CC support (NotificationServiceZwave).

Fixtures mirror a Ring Alarm Contact Sensor Gen2 paired to an IQ panel as an
"Other Devices" Z-Wave node: it reports open/closed as Home Security
Intrusion / idle notifications, and the panel forwards the raw frames on
ZWAVE_RESPONSE.
"""

from __future__ import annotations

import base64
import json
from unittest.mock import MagicMock

from qolsys_controller.automation_zwave.device import QolsysAutomationDeviceZwave
from qolsys_controller.automation_zwave.service_notification import NotificationServiceZwave, zwave_notification_kinds
from qolsys_controller.enum_qolsys import QolsysNotification, QolsysNotificationType
from qolsys_controller.enum_zwave import (
    ZwaveAccessControlEvent,
    ZwaveHomeSecurityEvent,
    ZwaveNotificationType,
)

from .zwave_service_helpers import make_zwave_device

HOME_SECURITY = ZwaveNotificationType.HOME_SECURITY
ACCESS_CONTROL = ZwaveNotificationType.ACCESS_CONTROL

INTRUSION = QolsysNotificationType.INTRUSION
TAMPER = QolsysNotificationType.TAMPER
MOTION = QolsysNotificationType.MOTION
DOOR = QolsysNotificationType.DOOR
GLASS_BREAKAGE = QolsysNotificationType.GLASS_BREAKAGE

# Raw ZWAVE_PAYLOAD values captured from a panel when the door opened and closed.
FRAME_OPEN = base64.b64decode("cQUAAAD/BwIA")  # 71 05 00 00 00 FF 07 02 00 -> Intrusion
FRAME_CLOSED = base64.b64decode("cQUAAAD/BwABAg==")  # 71 05 00 00 00 FF 07 00 01 02 -> idle (Intrusion)

NOTIFICATION_CAPABILITIES = json.dumps(
    {"ASSOCIATION_GROUPS": 3, "TYPE": "PUSH", "0": {"7": [2, 3, 11], "8": [1, 5], "9": [4, 5]}}
)


def _history(event: str, updated: int) -> dict[str, str]:
    return {"node_id": "8", "event": event, "created_date": "1", "updated_date": str(updated)}


def _make_service() -> tuple[NotificationServiceZwave, MagicMock]:
    device = make_zwave_device(virtual_node_id="8")
    service = NotificationServiceZwave(automation_device=device, endpoint=0)
    service.set_zwave_supported(HOME_SECURITY, [2, 3, 11])
    return service, device


def _make_device(history: list[dict[str, str]] | None = None) -> tuple[QolsysAutomationDeviceZwave, MagicMock]:
    controller = MagicMock()
    controller.panel.db.get_zwave_history.return_value = history or []
    zwave_node = {
        "node_id": "8",
        "node_name": "Front Door Sensor",
        "node_type": "Other Devices",
        "node_status": "Normal",
        "node_battery_level_value": "100",
        "command_class_list": "[94,159,108,85,89,133,128,112,90,122,135,114,142,113,115,134,132]",
        "multi_channel_details": "{}",
        "notification_capabilities": NOTIFICATION_CAPABILITIES,
    }
    automation = {
        "virtual_node_id": "8",
        "device_name": "Front Door Sensor",
        "device_type": "Other Devices",
        "protocol": "Z-Wave",
        "end_point": "0",
        "extras": '{"GENERIC_TYPE":7,"SPECIFIC_TYPE":1}',
        "node_battery_level_value": "100",
    }
    return QolsysAutomationDeviceZwave(controller, zwave_node, automation), controller


class TestNotificationService:
    def test_service_name(self) -> None:
        service, _ = _make_service()
        assert service.service_name == "NotificationService"

    def test_capabilities(self) -> None:
        service, _ = _make_service()
        assert service.supports(INTRUSION)
        assert service.supports(TAMPER)
        assert not service.supports(MOTION)
        assert not service.supports(DOOR)

    def test_state_unknown_until_reported(self) -> None:
        service, _ = _make_service()
        assert service.state(INTRUSION) is None
        assert service.state(TAMPER) is None

    def test_intrusion_then_idle_with_parameter(self) -> None:
        service, device = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        assert service.state(INTRUSION) is True
        assert service.state(TAMPER) is False

        service.handle_event(HOME_SECURITY, 0x00, bytes([ZwaveHomeSecurityEvent.INTRUSION]))
        assert service.state(INTRUSION) is False
        assert device.notify.call_count == 2

    def test_idle_with_parameter_only_clears_that_event(self) -> None:
        service, _ = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.TAMPERING_COVER_REMOVED)

        service.handle_event(HOME_SECURITY, 0x00, bytes([ZwaveHomeSecurityEvent.TAMPERING_COVER_REMOVED]))
        assert service.state(INTRUSION) is True
        assert service.state(TAMPER) is False

    def test_idle_without_parameter_clears_type(self) -> None:
        service, _ = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.TAMPERING_COVER_REMOVED)

        service.handle_event(HOME_SECURITY, 0x00)
        assert service.zwave_active_events(HOME_SECURITY) == set()

    def test_repeated_event_notifies_once(self) -> None:
        service, device = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        device.notify.assert_called_once()
        assert device.notify.call_args.args[0].type == QolsysNotification.AUTOMATION_UPDATE

    def test_glass_breakage_then_idle(self) -> None:
        service, _ = _make_service()
        service.set_zwave_supported(
            HOME_SECURITY, [ZwaveHomeSecurityEvent.GLASS_BREAKAGE_LOCATION, ZwaveHomeSecurityEvent.GLASS_BREAKAGE]
        )
        assert service.supports(GLASS_BREAKAGE)

        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.GLASS_BREAKAGE_LOCATION)
        assert service.state(GLASS_BREAKAGE) is True
        assert service.state(INTRUSION) is False

        service.handle_event(HOME_SECURITY, 0x00, bytes([ZwaveHomeSecurityEvent.GLASS_BREAKAGE_LOCATION]))
        assert service.state(GLASS_BREAKAGE) is False

    def test_access_control_door_events_are_exclusive(self) -> None:
        service, _ = _make_service()
        service.set_zwave_supported(
            ACCESS_CONTROL, [ZwaveAccessControlEvent.WINDOW_DOOR_OPEN, ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED]
        )
        assert service.supports(DOOR)

        service.handle_event(ACCESS_CONTROL, ZwaveAccessControlEvent.WINDOW_DOOR_OPEN)
        assert service.state(DOOR) is True

        service.handle_event(ACCESS_CONTROL, ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED)
        assert service.state(DOOR) is False
        assert service.zwave_active_events(ACCESS_CONTROL) == {ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED}


class TestRestoreFromHistory:
    def test_newest_intrusion_means_active(self) -> None:
        service, _ = _make_service()
        service.restore_from_history([_history("Home Security:State idle", 100), _history("Home Security:Intrusion", 200)])
        assert service.state(INTRUSION) is True

    def test_newest_idle_means_clear(self) -> None:
        service, _ = _make_service()
        service.restore_from_history([_history("Home Security:Intrusion", 100), _history("Home Security:State idle", 200)])
        assert service.state(INTRUSION) is False
        assert service.state(TAMPER) is False

    def test_unknown_event_name_stays_unknown(self) -> None:
        service, _ = _make_service()
        service.restore_from_history([_history("Home Security:Something new", 300), _history("Home Security:Intrusion", 1)])
        assert service.state(INTRUSION) is None

    def test_unsupported_or_unmapped_types_are_ignored(self) -> None:
        service, _ = _make_service()
        service.restore_from_history([_history("Power Management:State idle", 500), _history("Included", 600)])
        assert service.zwave_active_events(HOME_SECURITY) is None

    def test_does_not_override_reported_state(self) -> None:
        service, _ = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        service.restore_from_history([_history("Home Security:State idle", 999)])
        assert service.state(INTRUSION) is True


class TestZwaveDeviceNotifications:
    def test_capabilities_create_service(self) -> None:
        device, _ = _make_device()
        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None
        assert service.zwave_supported[HOME_SECURITY] == {2, 3, 11}
        assert service.state(INTRUSION) is None

    def test_no_capabilities_no_service(self) -> None:
        device, _ = _make_device()
        assert device.service_get(NotificationServiceZwave, 1) is None

    def test_no_service_without_supported_notification_type(self) -> None:
        # Power Management and System events map to no notification: the endpoint gets no service.
        device, _ = _make_device()
        device.notification_capabilities = json.dumps({"1": {"8": [1, 5], "9": [4, 5]}})
        assert device.service_get(NotificationServiceZwave, 1) is None

    def test_no_service_for_unmapped_home_security_events(self) -> None:
        # Magnetic field interference (0x0B) alone is a Home Security event that maps to no notification.
        device, _ = _make_device()
        device.notification_capabilities = json.dumps({"1": {"7": [ZwaveHomeSecurityEvent.MAGNETIC_FIELD_INTERFERENCE]}})
        assert device.service_get(NotificationServiceZwave, 1) is None

    def test_zwave_notification_kinds(self) -> None:
        assert zwave_notification_kinds(HOME_SECURITY, {2, 3, 11}) == [INTRUSION, TAMPER]
        assert zwave_notification_kinds(HOME_SECURITY, {ZwaveHomeSecurityEvent.GLASS_BREAKAGE}) == [GLASS_BREAKAGE]
        assert zwave_notification_kinds(ACCESS_CONTROL, {ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED}) == [DOOR]
        assert zwave_notification_kinds(ZwaveNotificationType.POWER_MANAGEMENT, {1, 5}) == []

    def test_raw_frames_drive_state(self) -> None:
        device, _ = _make_device()
        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None

        device.update_raw(FRAME_OPEN)
        assert service.state(INTRUSION) is True

        device.update_raw(FRAME_CLOSED)
        assert service.state(INTRUSION) is False

    def test_initial_state_restored_from_panel_history(self) -> None:
        history = [
            _history("Included", 10),
            _history("Home Security:State idle", 1797396966486),
            _history("Home Security:Intrusion", 1797396966134),
        ]
        device, controller = _make_device(history)
        controller.panel.db.get_zwave_history.assert_called_with("8")

        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None
        assert service.state(INTRUSION) is False

    def test_short_v1_alarm_report_is_ignored(self) -> None:
        device, _ = _make_device()
        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None
        device.update_raw(bytes([0x71, 0x05, 0x15, 0xFF]))
        assert service.state(INTRUSION) is None

    def test_unknown_event_is_ignored(self) -> None:
        device, _ = _make_device()
        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None
        device.update_raw(bytes([0x71, 0x05, 0x00, 0x00, 0x00, 0xFF, 0x07, 0xFE, 0x00]))
        assert service.zwave_active_events(HOME_SECURITY) is None

    def test_multichannel_encapsulated_report_reaches_endpoint(self) -> None:
        device, _ = _make_device()
        device.notification_capabilities = json.dumps({"1": {"7": [2]}})
        service = device.service_get(NotificationServiceZwave, 1)
        assert service is not None

        # Multi Channel Command Encapsulation from source endpoint 1.
        device.update_raw(bytes([0x60, 0x0D, 0x01, 0x00]) + FRAME_OPEN)
        assert service.state(INTRUSION) is True

    def test_to_dict_event_includes_notification_service(self) -> None:
        device, _ = _make_device()
        device.update_raw(FRAME_OPEN)
        services = device.to_dict_event()["state"]["services"]
        notification = next(s for s in services if s["service_type"] == "NotificationService")
        assert notification["state"]["intrusion"] is True
        assert notification["state"]["tamper"] is False
        assert notification["capabilities"]["supported"] == ["intrusion", "tamper"]
