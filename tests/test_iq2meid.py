"""Live dbChanged messages must update the local database, then the controller state."""

from __future__ import annotations

import logging
from typing import Any

import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.enum_qolsys import PartitionQuickExitState, QolsysNotification
from qolsys_controller.panel import QolsysPanel


@pytest.fixture
def panel() -> QolsysPanel:
    return QolsysController().panel


def send(panel: QolsysPanel, op: str, uri: str, values: dict[str, Any] | None = None, **fields: Any) -> None:
    panel.parse_iq2meid_message({"eventName": "dbChanged", "dbOperation": op, "uri": uri, "contentValues": values, **fields})


def test_every_table_has_a_reaction(panel: QolsysPanel) -> None:
    assert set(panel._reactions) == {table.uri for table in panel.db._table_array}


def test_every_table_accepts_every_operation(panel: QolsysPanel) -> None:
    for table in panel.db._table_array:
        if not table._implemented:
            continue

        key = table._columns[0]
        zone = {"zoneid": "1"} if table is panel.db.table_sensor else {}  # a zone needs a numeric id
        count = f"SELECT COUNT(*) FROM {table.table} WHERE {key} = ?"

        send(panel, "insert", table.uri, {key: "1", **zone})
        send(panel, "update", table.uri, {key: "2"}, selection=f"{key}=?", selectionArgs=["1"])
        assert panel.db.cursor.execute(count, ("2",)).fetchone() == (1,), table.table

        send(panel, "delete", table.uri, selection=f"{key}=?", selectionArgs=["2"])
        assert panel.db.cursor.execute(count, ("2",)).fetchone() == (0,), table.table


def test_sensor_messages_update_zones(panel: QolsysPanel) -> None:
    uri = panel.db.table_sensor.uri
    selection: dict[str, Any] = {"selection": "zoneid=?", "selectionArgs": ["1"]}

    send(panel, "insert", uri, {"_id": "1", "zoneid": "1", "sensorname": "Door", "sensorstatus": "Closed"})
    zone = panel._controller.state.zone("1")
    assert zone is not None

    send(panel, "update", uri, {"zoneid": "1", "sensorstatus": "Open"}, **selection)
    assert zone.sensorstatus.value == "Open"

    send(panel, "delete", uri, **selection)
    assert panel._controller.state.zones == []


def test_setting_notification_is_sent_only_when_value_changes(panel: QolsysPanel) -> None:
    uri = panel.db.table_qolsyssettings.uri
    row = {"name": "AC_STATUS", "partition_id": "0"}
    selection: dict[str, Any] = {"selection": "name=?", "selectionArgs": ["AC_STATUS"]}
    events: list[Any] = []
    panel._controller.state.register(QolsysNotification.PANEL_SETTINGS_UPDATE, events.append)

    send(panel, "insert", uri, {"_id": "1", **row, "value": "ON"})
    send(panel, "update", uri, {**row, "value": "ON"}, **selection)
    assert events == []

    send(panel, "update", uri, {**row, "value": "OFF"}, **selection)
    assert len(events) == 1
    assert panel.AC_STATUS == "OFF"


def test_unknown_uri_and_operation_are_logged(panel: QolsysPanel, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.DEBUG):
        send(panel, "insert", "content://unknown", {"_id": "1", "zoneid": "1"})
        send(panel, "replace", panel.db.table_sensor.uri, {"_id": "1", "zoneid": "1"})

    assert "iq2meid unknown uri: content://unknown" in caplog.text
    assert "Unknown database operation: replace (table: sensor)" in caplog.text
    assert panel.db.get_zones() == []


@pytest.mark.parametrize("op", ["insert", "update"])
def test_quick_exit_state_is_updated(panel: QolsysPanel, op: str) -> None:
    send(panel, "insert", panel.db.table_partition.uri, {"_id": "1", "partition_id": "0", "name": "Home"})
    partition = panel._controller.state.partition("0")
    assert partition is not None
    state = next(s for s in PartitionQuickExitState if s != partition.quick_exit_state)

    row = {"partition_id": "0", "name": "QUICK_EXIT_STATE", "value": state.value, "extraparams": '{"delayPageTime": 60}'}
    send(panel, op, panel.db.table_state.uri, row, selection="name=?", selectionArgs=["QUICK_EXIT_STATE"])

    assert partition.quick_exit_state == state
    assert partition.quick_exit_delay == 60
