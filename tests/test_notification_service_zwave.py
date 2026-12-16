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
from qolsys_controller.automation_zwave.service_notification import NotificationServiceZwave
from qolsys_controller.enum_qolsys import QolsysNotification
from qolsys_controller.enum_zwave import (
    ZwaveAccessControlEvent,
    ZwaveHomeSecurityEvent,
    ZwaveNotificationType,
)

from .zwave_service_helpers import make_zwave_device

HOME_SECURITY = ZwaveNotificationType.HOME_SECURITY
ACCESS_CONTROL = ZwaveNotificationType.ACCESS_CONTROL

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
    service.set_supported(HOME_SECURITY, [2, 3, 11])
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
        assert service.supports_intrusion()
        assert service.supports_tamper()
        assert not service.supports_motion()
        assert not service.supports_door()

    def test_state_unknown_until_reported(self) -> None:
        service, _ = _make_service()
        assert service.is_intrusion is None
        assert service.is_tampered is None

    def test_intrusion_then_idle_with_parameter(self) -> None:
        service, device = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        assert service.is_intrusion is True
        assert service.is_tampered is False

        service.handle_event(HOME_SECURITY, 0x00, bytes([ZwaveHomeSecurityEvent.INTRUSION]))
        assert service.is_intrusion is False
        assert device.notify.call_count == 2

    def test_idle_with_parameter_only_clears_that_event(self) -> None:
        service, _ = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.TAMPERING_COVER_REMOVED)

        service.handle_event(HOME_SECURITY, 0x00, bytes([ZwaveHomeSecurityEvent.TAMPERING_COVER_REMOVED]))
        assert service.is_intrusion is True
        assert service.is_tampered is False

    def test_idle_without_parameter_clears_type(self) -> None:
        service, _ = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.TAMPERING_COVER_REMOVED)

        service.handle_event(HOME_SECURITY, 0x00)
        assert service.active_events(HOME_SECURITY) == set()

    def test_repeated_event_notifies_once(self) -> None:
        service, device = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        device.notify.assert_called_once()
        assert device.notify.call_args.args[0].type == QolsysNotification.AUTOMATION_UPDATE

    def test_access_control_door_events_are_exclusive(self) -> None:
        service, _ = _make_service()
        service.set_supported(
            ACCESS_CONTROL, [ZwaveAccessControlEvent.WINDOW_DOOR_OPEN, ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED]
        )
        assert service.supports_door()

        service.handle_event(ACCESS_CONTROL, ZwaveAccessControlEvent.WINDOW_DOOR_OPEN)
        assert service.is_door_open is True

        service.handle_event(ACCESS_CONTROL, ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED)
        assert service.is_door_open is False
        assert service.active_events(ACCESS_CONTROL) == {ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED}


class TestRestoreFromHistory:
    def test_newest_intrusion_means_active(self) -> None:
        service, _ = _make_service()
        service.restore_from_history([_history("Home Security:State idle", 100), _history("Home Security:Intrusion", 200)])
        assert service.is_intrusion is True

    def test_newest_idle_means_clear(self) -> None:
        service, _ = _make_service()
        service.restore_from_history([_history("Home Security:Intrusion", 100), _history("Home Security:State idle", 200)])
        assert service.is_intrusion is False
        assert service.is_tampered is False

    def test_unknown_event_name_stays_unknown(self) -> None:
        service, _ = _make_service()
        service.restore_from_history([_history("Home Security:Something new", 300), _history("Home Security:Intrusion", 1)])
        assert service.is_intrusion is None

    def test_unsupported_or_unmapped_types_are_ignored(self) -> None:
        service, _ = _make_service()
        service.restore_from_history([_history("Power Management:State idle", 500), _history("Included", 600)])
        assert service.active_events(HOME_SECURITY) is None

    def test_does_not_override_reported_state(self) -> None:
        service, _ = _make_service()
        service.handle_event(HOME_SECURITY, ZwaveHomeSecurityEvent.INTRUSION)
        service.restore_from_history([_history("Home Security:State idle", 999)])
        assert service.is_intrusion is True


class TestZwaveDeviceNotifications:
    def test_capabilities_create_service(self) -> None:
        device, _ = _make_device()
        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None
        assert service.supported[HOME_SECURITY] == {2, 3, 11}
        assert service.is_intrusion is None

    def test_no_capabilities_no_service(self) -> None:
        device, _ = _make_device()
        assert device.service_get(NotificationServiceZwave, 1) is None

    def test_raw_frames_drive_state(self) -> None:
        device, _ = _make_device()
        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None

        device.update_raw(FRAME_OPEN)
        assert service.is_intrusion is True

        device.update_raw(FRAME_CLOSED)
        assert service.is_intrusion is False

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
        assert service.is_intrusion is False

    def test_short_v1_alarm_report_is_ignored(self) -> None:
        device, _ = _make_device()
        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None
        device.update_raw(bytes([0x71, 0x05, 0x15, 0xFF]))
        assert service.is_intrusion is None

    def test_unknown_event_is_ignored(self) -> None:
        device, _ = _make_device()
        service = device.service_get(NotificationServiceZwave, 0)
        assert service is not None
        device.update_raw(bytes([0x71, 0x05, 0x00, 0x00, 0x00, 0xFF, 0x07, 0xFE, 0x00]))
        assert service.active_events(HOME_SECURITY) is None

    def test_multichannel_encapsulated_report_reaches_endpoint(self) -> None:
        device, _ = _make_device()
        device.notification_capabilities = json.dumps({"1": {"7": [2]}})
        service = device.service_get(NotificationServiceZwave, 1)
        assert service is not None

        # Multi Channel Command Encapsulation from source endpoint 1.
        device.update_raw(bytes([0x60, 0x0D, 0x01, 0x00]) + FRAME_OPEN)
        assert service.is_intrusion is True

    def test_to_dict_event_includes_notification_service(self) -> None:
        device, _ = _make_device()
        device.update_raw(FRAME_OPEN)
        services = device.to_dict_event()["state"]["services"]
        notification = next(s for s in services if s["service_type"] == "NotificationService")
        assert notification["state"]["is_intrusion"] is True
        assert notification["capabilities"]["supports_intrusion"] is True
