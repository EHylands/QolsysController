"""Tests for forwarding live Z-Wave history rows (lock activity, wrong codes) to the automation device."""

from __future__ import annotations

from unittest.mock import MagicMock

from qolsys_controller.enum_qolsys import QolsysNotification
from qolsys_controller.panel import QolsysPanel

ZWAVE_HISTORY_URI = "content://com.qolsys.qolsysprovider.ZDeviceHistoryContentProvider/zwave_history"

# Row an IQ panel sent when a wrong code was entered on a Kwikset Z-Wave lock (node 6).
ROW = {
    "request": "Request",
    "ack": "Y",
    "source": "Panel",
    "device_name": "Front Door",
    "protocol": "Z-Wave",
    "response": "Response",
    "created_date": "1797519084928",
    "updated_date": "1797519084928",
    "_id": "15448",
    "event": "Home Security:Tampering, invalid code",
    "field_type": "RECORDS",
    "node_id": "6",
}


def _make_panel() -> tuple[QolsysPanel, MagicMock]:
    controller = MagicMock()
    device = MagicMock()
    controller.state.automation_device.side_effect = lambda node_id: device if node_id == "6" else None
    return QolsysPanel(controller), device


def _insert(row: dict[str, str]) -> dict[str, object]:
    return {"eventName": "dbChanged", "dbOperation": "insert", "uri": ZWAVE_HISTORY_URI, "contentValues": row}


def test_live_insert_notifies_device() -> None:
    panel, device = _make_panel()

    panel.parse_iq2meid_message(_insert(ROW))

    event = device.notify.call_args.args[0]
    assert event.type == QolsysNotification.AUTOMATION_HISTORY_EVENT
    assert event.source is device
    assert event.data["event"] == "Home Security:Tampering, invalid code"
    assert panel.db.get_zwave_history("6")[0]["_id"] == "15448"


def test_unknown_node_is_stored_without_notifying() -> None:
    panel, device = _make_panel()

    panel.parse_iq2meid_message(_insert({**ROW, "node_id": "99"}))

    device.notify.assert_not_called()
    assert panel.db.get_zwave_history("99")


def test_database_load_does_not_replay_history() -> None:
    panel, device = _make_panel()

    panel.db.load_db([{"uri": ZWAVE_HISTORY_URI, "resultSet": [ROW]}])

    device.notify.assert_not_called()
    assert panel.db.get_zwave_history("6")
