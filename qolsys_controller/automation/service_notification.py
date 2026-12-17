from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from qolsys_controller.automation.service import AutomationService
from qolsys_controller.enum_qolsys import QolsysNotification, QolsysNotificationType
from qolsys_controller.observable import Event

if TYPE_CHECKING:
    from qolsys_controller.automation.device import QolsysAutomationDevice

LOGGER = logging.getLogger(__name__)


class NotificationService(AutomationService):
    """Binary notification states reported by a device endpoint.

    Protocol services declare the notifications the device supports and translate their
    reports into states. True means active: intrusion or motion detected, tampered,
    door/window open. A supported notification whose state was never reported is None.
    """

    def __init__(self, automation_device: QolsysAutomationDevice, endpoint: int = 0) -> None:
        super().__init__(automation_device=automation_device, endpoint=endpoint)
        self._service_name = "NotificationService"
        # Key present = supported, None = state not reported yet
        self._states: dict[QolsysNotificationType, bool | None] = {}

    @property
    def supported(self) -> list[QolsysNotificationType]:
        return list(self._states)

    def supports(self, kind: QolsysNotificationType) -> bool:
        return kind in self._states

    def add_supported(self, kind: QolsysNotificationType) -> None:
        # Capability discovery runs while the device is built, like CentralSceneService.set_supported: no notification
        if kind not in self._states:
            self._states[kind] = None

    def state(self, kind: QolsysNotificationType) -> bool | None:
        return self._states.get(kind)

    def set_state(self, kind: QolsysNotificationType, value: bool) -> None:
        self.set_states({kind: value})

    def set_states(self, states: dict[QolsysNotificationType, bool]) -> None:
        """Update several states from one report, notifying once if any changed."""
        changed = False
        for kind, value in states.items():
            if kind not in self._states:
                LOGGER.debug("%s - unsupported notification: %s", self.prefix, kind)
                continue

            if self._states[kind] != value:
                self._states[kind] = value
                LOGGER.debug("%s - %s: %s", self.prefix, kind, value)
                changed = True

        if changed:
            self.automation_device.notify(
                Event(QolsysNotification.AUTOMATION_UPDATE, self.automation_device, self.automation_device.to_dict_event())
            )

    def update_automation_service(self) -> None:
        pass

    def info(self) -> list[str]:
        return [f"{self.prefix} - {kind}: {value}" for kind, value in self._states.items()]

    def to_dict_event(self) -> dict[str, Any]:
        return {
            "service_type": self.service_name,
            "state": {kind.value: value for kind, value in self._states.items()},
            "attributes": {
                "endpoint": self.endpoint,
            },
            "capabilities": {
                "supported": [kind.value for kind in self._states],
            },
        }
