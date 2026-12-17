"""Tests for the protocol-independent NotificationService."""

from __future__ import annotations

from unittest.mock import MagicMock

from qolsys_controller.automation.service_notification import NotificationService
from qolsys_controller.enum_qolsys import QolsysNotification, QolsysNotificationType

INTRUSION = QolsysNotificationType.INTRUSION
TAMPER = QolsysNotificationType.TAMPER
MOTION = QolsysNotificationType.MOTION


def _make_service(*supported: QolsysNotificationType) -> tuple[NotificationService, MagicMock]:
    device = MagicMock()
    device.to_dict_event.return_value = {}
    service = NotificationService(automation_device=device, endpoint=2)
    for kind in supported:
        service.add_supported(kind)
    return service, device


class TestNotificationService:
    def test_service_name(self) -> None:
        service, _ = _make_service()
        assert service.service_name == "NotificationService"

    def test_add_supported_starts_unknown_without_notifying(self) -> None:
        service, device = _make_service(INTRUSION, TAMPER)
        assert service.supported == [INTRUSION, TAMPER]
        assert service.supports(INTRUSION)
        assert not service.supports(MOTION)
        assert service.state(INTRUSION) is None
        device.notify.assert_not_called()

    def test_set_state_notifies_on_change_only(self) -> None:
        service, device = _make_service(INTRUSION)
        service.set_state(INTRUSION, True)
        service.set_state(INTRUSION, True)
        assert service.state(INTRUSION) is True
        device.notify.assert_called_once()
        assert device.notify.call_args.args[0].type == QolsysNotification.AUTOMATION_UPDATE

    def test_false_after_unknown_is_a_change(self) -> None:
        service, device = _make_service(INTRUSION)
        service.set_state(INTRUSION, False)
        assert service.state(INTRUSION) is False
        device.notify.assert_called_once()

    def test_unsupported_state_is_ignored(self) -> None:
        service, device = _make_service(INTRUSION)
        service.set_state(MOTION, True)
        assert service.state(MOTION) is None
        assert not service.supports(MOTION)
        device.notify.assert_not_called()

    def test_set_states_notifies_once(self) -> None:
        service, device = _make_service(INTRUSION, TAMPER)
        service.set_states({INTRUSION: True, TAMPER: False})
        assert service.state(INTRUSION) is True
        assert service.state(TAMPER) is False
        device.notify.assert_called_once()

    def test_to_dict_event(self) -> None:
        service, _ = _make_service(INTRUSION, TAMPER)
        service.set_state(INTRUSION, True)
        assert service.to_dict_event() == {
            "service_type": "NotificationService",
            "state": {"intrusion": True, "tamper": None},
            "attributes": {"endpoint": 2},
            "capabilities": {"supported": ["intrusion", "tamper"]},
        }
