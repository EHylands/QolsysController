from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from qolsys_controller.automation.service import AutomationService
from qolsys_controller.enum_qolsys import QolsysNotification
from qolsys_controller.enum_zwave import (
    ZWAVE_NOTIFICATION_EVENT_IDLE,
    ZWAVE_NOTIFICATION_EXCLUSIVE_EVENTS,
    ZwaveAccessControlEvent,
    ZwaveHomeSecurityEvent,
    ZwaveNotificationType,
)
from qolsys_controller.observable import Event

if TYPE_CHECKING:
    from qolsys_controller.automation.device import QolsysAutomationDevice

LOGGER = logging.getLogger(__name__)


class NotificationService(AutomationService):
    """Stateful notifications (Z-Wave Notification CC) reported by a device endpoint.

    The device advertises the notification types and events it supports. For each
    notification type the service keeps the set of events currently active; a type
    whose state was never reported or restored is unknown (``None``).
    """

    # Events grouped into the binary states exposed through the convenience properties.
    INTRUSION_EVENTS: frozenset[int] = frozenset({ZwaveHomeSecurityEvent.INTRUSION_LOCATION, ZwaveHomeSecurityEvent.INTRUSION})
    TAMPER_EVENTS: frozenset[int] = frozenset(
        {
            ZwaveHomeSecurityEvent.TAMPERING_COVER_REMOVED,
            ZwaveHomeSecurityEvent.TAMPERING_INVALID_CODE,
            ZwaveHomeSecurityEvent.TAMPERING_PRODUCT_MOVED,
        }
    )
    MOTION_EVENTS: frozenset[int] = frozenset({ZwaveHomeSecurityEvent.MOTION_LOCATION, ZwaveHomeSecurityEvent.MOTION})
    DOOR_OPEN_EVENTS: frozenset[int] = frozenset({ZwaveAccessControlEvent.WINDOW_DOOR_OPEN})
    DOOR_EVENTS: frozenset[int] = frozenset(
        {ZwaveAccessControlEvent.WINDOW_DOOR_OPEN, ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED}
    )

    def __init__(self, automation_device: QolsysAutomationDevice, endpoint: int = 0) -> None:
        super().__init__(automation_device=automation_device, endpoint=endpoint)
        self._service_name = "NotificationService"
        self._supported: dict[int, set[int]] = {}
        self._active: dict[int, set[int]] = {}

    # -----------------------------
    # capabilities
    # -----------------------------

    @property
    def supported(self) -> dict[int, set[int]]:
        """Supported events, keyed by notification type."""
        return self._supported

    def set_supported(self, notification_type: int, events: list[int]) -> None:
        self._supported[notification_type] = {int(event) for event in events}

    def supports(self, notification_type: int, events: frozenset[int] | set[int]) -> bool:
        return bool(self._supported.get(notification_type, set()) & events)

    def supports_intrusion(self) -> bool:
        return self.supports(ZwaveNotificationType.HOME_SECURITY, self.INTRUSION_EVENTS)

    def supports_tamper(self) -> bool:
        return self.supports(ZwaveNotificationType.HOME_SECURITY, self.TAMPER_EVENTS)

    def supports_motion(self) -> bool:
        return self.supports(ZwaveNotificationType.HOME_SECURITY, self.MOTION_EVENTS)

    def supports_door(self) -> bool:
        return self.supports(ZwaveNotificationType.ACCESS_CONTROL, self.DOOR_EVENTS)

    # -----------------------------
    # state
    # -----------------------------

    def active_events(self, notification_type: int) -> set[int] | None:
        """Active events for a notification type, or None while its state is unknown."""
        active = self._active.get(notification_type)
        return set(active) if active is not None else None

    def is_active(self, notification_type: int, events: frozenset[int] | set[int]) -> bool | None:
        active = self._active.get(notification_type)
        if active is None:
            return None
        return bool(active & events)

    @property
    def is_intrusion(self) -> bool | None:
        return self.is_active(ZwaveNotificationType.HOME_SECURITY, self.INTRUSION_EVENTS)

    @property
    def is_tampered(self) -> bool | None:
        return self.is_active(ZwaveNotificationType.HOME_SECURITY, self.TAMPER_EVENTS)

    @property
    def is_motion(self) -> bool | None:
        return self.is_active(ZwaveNotificationType.HOME_SECURITY, self.MOTION_EVENTS)

    @property
    def is_door_open(self) -> bool | None:
        return self.is_active(ZwaveNotificationType.ACCESS_CONTROL, self.DOOR_OPEN_EVENTS)

    def set_state(self, notification_type: int, active_events: set[int]) -> None:
        """Replace the state of a notification type (used to restore a known state)."""
        self._apply(notification_type, set(active_events))

    def handle_event(self, notification_type: int, event: int, event_parameters: bytes = b"") -> None:
        """Apply a notification event to the current state.

        ``State idle`` clears the event named in its first parameter, or the whole
        type when no parameter is sent. Any other event becomes active, and clears
        the other events of its exclusive group if it belongs to one.
        """
        active = set(self._active.get(notification_type, set()))

        if event == ZWAVE_NOTIFICATION_EVENT_IDLE:
            if event_parameters:
                active.discard(event_parameters[0])
            else:
                active.clear()
        else:
            # IntEnum keys hash like ints, so a raw notification type looks them up directly.
            for group in ZWAVE_NOTIFICATION_EXCLUSIVE_EVENTS.get(notification_type, []):
                if event in group:
                    active -= group
            active.add(event)

        self._apply(notification_type, active)

    def _apply(self, notification_type: int, active: set[int]) -> None:
        if self._active.get(notification_type) == active:
            return

        self._active[notification_type] = active
        LOGGER.debug(
            "%s - notification type 0x%02X: active events %s",
            self.prefix,
            notification_type,
            sorted(f"0x{event:02X}" for event in active),
        )
        self.automation_device.notify(
            Event(QolsysNotification.AUTOMATION_UPDATE, self.automation_device, self.automation_device.to_dict_event())
        )

    def update_automation_service(self) -> None:
        pass

    def info(self) -> list[str]:
        str = []
        for notification_type, events in sorted(self._supported.items()):
            active = self._active.get(notification_type)
            str.append(
                f"{self.prefix} - type 0x{notification_type:02X}: supported {sorted(events)}, "
                f"active {sorted(active) if active is not None else 'unknown'}"
            )
        return str

    def to_dict_event(self) -> dict[str, Any]:
        return {
            "service_type": self.service_name,
            "state": {
                "is_intrusion": self.is_intrusion,
                "is_tampered": self.is_tampered,
                "is_motion": self.is_motion,
                "is_door_open": self.is_door_open,
                "active_events": {notification_type: sorted(active) for notification_type, active in self._active.items()},
            },
            "attributes": {
                "endpoint": self.endpoint,
            },
            "capabilities": {
                "supported": {notification_type: sorted(events) for notification_type, events in self._supported.items()},
                "supports_intrusion": self.supports_intrusion(),
                "supports_tamper": self.supports_tamper(),
                "supports_motion": self.supports_motion(),
                "supports_door": self.supports_door(),
            },
        }
