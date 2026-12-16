from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from qolsys_controller.automation.service_notification import NotificationService
from qolsys_controller.enum_zwave import (
    ZWAVE_NOTIFICATION_PANEL_EVENT,
    ZWAVE_NOTIFICATION_PANEL_IDLE,
    ZWAVE_NOTIFICATION_PANEL_TYPE,
)

if TYPE_CHECKING:
    from qolsys_controller.automation.device import QolsysAutomationDevice

LOGGER = logging.getLogger(__name__)


class NotificationServiceZwave(NotificationService):
    def __init__(self, automation_device: QolsysAutomationDevice, endpoint: int = 0) -> None:
        super().__init__(automation_device=automation_device, endpoint=endpoint)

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
            if row_type is None or row_type not in self.supported:
                continue

            try:
                updated = int(row.get("updated_date") or row.get("created_date") or 0)
            except ValueError:
                continue

            if row_type not in latest or updated > latest[row_type][0]:
                latest[row_type] = (updated, event_name.strip())

        for notification_type, (_, event_name) in latest.items():
            if self.active_events(notification_type) is not None:
                continue

            if event_name == ZWAVE_NOTIFICATION_PANEL_IDLE:
                self.set_state(notification_type, set())
                continue

            event = ZWAVE_NOTIFICATION_PANEL_EVENT.get((notification_type, event_name))
            if event is None:
                LOGGER.debug("%s - not restoring from unknown history event: %s", self.prefix, event_name)
                continue

            self.set_state(notification_type, {event})

    def update_automation_service(self) -> None:
        pass
