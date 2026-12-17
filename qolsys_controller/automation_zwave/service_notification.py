from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from qolsys_controller.automation.service_notification import NotificationService
from qolsys_controller.enum_qolsys import QolsysNotificationType
from qolsys_controller.enum_zwave import (
    ZWAVE_NOTIFICATION_EVENT_IDLE,
    ZWAVE_NOTIFICATION_EXCLUSIVE_EVENTS,
    ZWAVE_NOTIFICATION_PANEL_EVENT,
    ZWAVE_NOTIFICATION_PANEL_IDLE,
    ZWAVE_NOTIFICATION_PANEL_TYPE,
    ZwaveAccessControlEvent,
    ZwaveHomeSecurityEvent,
    ZwaveNotificationType,
)

if TYPE_CHECKING:
    from qolsys_controller.automation.device import QolsysAutomationDevice

LOGGER = logging.getLogger(__name__)

INTRUSION_EVENTS: frozenset[int] = frozenset({ZwaveHomeSecurityEvent.INTRUSION_LOCATION, ZwaveHomeSecurityEvent.INTRUSION})
TAMPER_EVENTS: frozenset[int] = frozenset(
    {
        ZwaveHomeSecurityEvent.TAMPERING_COVER_REMOVED,
        ZwaveHomeSecurityEvent.TAMPERING_INVALID_CODE,
        ZwaveHomeSecurityEvent.TAMPERING_PRODUCT_MOVED,
    }
)
MOTION_EVENTS: frozenset[int] = frozenset({ZwaveHomeSecurityEvent.MOTION_LOCATION, ZwaveHomeSecurityEvent.MOTION})
GLASS_BREAKAGE_EVENTS: frozenset[int] = frozenset(
    {ZwaveHomeSecurityEvent.GLASS_BREAKAGE_LOCATION, ZwaveHomeSecurityEvent.GLASS_BREAKAGE}
)
DOOR_OPEN_EVENTS: frozenset[int] = frozenset({ZwaveAccessControlEvent.WINDOW_DOOR_OPEN})
DOOR_EVENTS: frozenset[int] = frozenset({ZwaveAccessControlEvent.WINDOW_DOOR_OPEN, ZwaveAccessControlEvent.WINDOW_DOOR_CLOSED})

# Notification -> (Z-Wave notification type, events that make it active, events that make it supported)
ZWAVE_NOTIFICATIONS: dict[QolsysNotificationType, tuple[int, frozenset[int], frozenset[int]]] = {
    QolsysNotificationType.INTRUSION: (ZwaveNotificationType.HOME_SECURITY, INTRUSION_EVENTS, INTRUSION_EVENTS),
    QolsysNotificationType.TAMPER: (ZwaveNotificationType.HOME_SECURITY, TAMPER_EVENTS, TAMPER_EVENTS),
    QolsysNotificationType.MOTION: (ZwaveNotificationType.HOME_SECURITY, MOTION_EVENTS, MOTION_EVENTS),
    QolsysNotificationType.GLASS_BREAKAGE: (ZwaveNotificationType.HOME_SECURITY, GLASS_BREAKAGE_EVENTS, GLASS_BREAKAGE_EVENTS),
    QolsysNotificationType.DOOR: (ZwaveNotificationType.ACCESS_CONTROL, DOOR_OPEN_EVENTS, DOOR_EVENTS),
}


def zwave_notification_kinds(notification_type: int, events: set[int]) -> list[QolsysNotificationType]:
    """Notifications exposed by a Z-Wave notification type, given its supported events."""
    return [
        kind
        for kind, (zwave_type, _, supported_events) in ZWAVE_NOTIFICATIONS.items()
        if zwave_type == notification_type and events & supported_events
    ]


class NotificationServiceZwave(NotificationService):
    """Notification CC: keeps the active events of each Z-Wave notification type and maps them to states.

    A notification type whose state was never reported or restored is unknown (None).
    """

    def __init__(self, automation_device: QolsysAutomationDevice, endpoint: int = 0) -> None:
        super().__init__(automation_device=automation_device, endpoint=endpoint)
        self._zwave_supported: dict[int, set[int]] = {}
        self._zwave_active: dict[int, set[int]] = {}

    @property
    def zwave_supported(self) -> dict[int, set[int]]:
        """Supported events, keyed by Z-Wave notification type."""
        return self._zwave_supported

    def set_zwave_supported(self, notification_type: int, events: list[int]) -> None:
        self._zwave_supported[notification_type] = {int(event) for event in events}

        for kind in zwave_notification_kinds(notification_type, self._zwave_supported[notification_type]):
            self.add_supported(kind)

    def zwave_active_events(self, notification_type: int) -> set[int] | None:
        """Active events for a Z-Wave notification type, or None while its state is unknown."""
        active = self._zwave_active.get(notification_type)
        return set(active) if active is not None else None

    def set_zwave_state(self, notification_type: int, active_events: set[int]) -> None:
        """Replace the active events of a notification type (used to restore a known state)."""
        self._apply(notification_type, set(active_events))

    def handle_event(self, notification_type: int, event: int, event_parameters: bytes = b"") -> None:
        """Apply a notification event to the current state.

        ``State idle`` clears the event named in its first parameter, or the whole
        type when no parameter is sent. Any other event becomes active, and clears
        the other events of its exclusive group if it belongs to one.
        """
        active = set(self._zwave_active.get(notification_type, set()))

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
        if self._zwave_active.get(notification_type) == active:
            return

        self._zwave_active[notification_type] = active
        LOGGER.debug(
            "%s - notification type 0x%02X: active events %s",
            self.prefix,
            notification_type,
            sorted(f"0x{event:02X}" for event in active),
        )

        self.set_states(
            {
                kind: bool(active & active_events)
                for kind, (zwave_type, active_events, _) in ZWAVE_NOTIFICATIONS.items()
                if zwave_type == notification_type and self.supports(kind)
            }
        )

    def restore_from_history(self, history: list[dict[str, str]]) -> None:
        """Restore unknown notification states from the panel's zwave_history rows.

        Battery sensors only report on change, so after a restart the state would stay
        unknown until the next event. The panel keeps one row per distinct event and
        bumps its updated_date each time the event recurs, so the newest row of a
        notification type tells its current state: "State idle" means nothing active,
        a known event name means that event is active. Rows with unknown names leave
        the type unknown rather than guessing.
        """
        latest: dict[int, tuple[int, str]] = {}

        for row in history:
            type_name, _, event_name = row.get("event", "").partition(":")
            row_type = ZWAVE_NOTIFICATION_PANEL_TYPE.get(type_name.strip())
            if row_type is None or row_type not in self._zwave_supported:
                continue

            try:
                updated = int(row.get("updated_date") or row.get("created_date") or 0)
            except ValueError:
                continue

            if row_type not in latest or updated > latest[row_type][0]:
                latest[row_type] = (updated, event_name.strip())

        for notification_type, (_, event_name) in latest.items():
            if self.zwave_active_events(notification_type) is not None:
                continue

            if event_name == ZWAVE_NOTIFICATION_PANEL_IDLE:
                self.set_zwave_state(notification_type, set())
                continue

            event = ZWAVE_NOTIFICATION_PANEL_EVENT.get((notification_type, event_name))
            if event is None:
                LOGGER.debug("%s - not restoring from unknown history event: %s", self.prefix, event_name)
                continue

            self.set_zwave_state(notification_type, {event})

    def update_automation_service(self) -> None:
        pass

    def info(self) -> list[str]:
        str = super().info()
        for notification_type, events in sorted(self._zwave_supported.items()):
            active = self._zwave_active.get(notification_type)
            str.append(
                f"{self.prefix} - type 0x{notification_type:02X}: supported {sorted(events)}, "
                f"active {sorted(active) if active is not None else 'unknown'}"
            )
        return str
