"""The local database must stay in sync with the panel."""

from __future__ import annotations

import logging
from typing import Any
from unittest.mock import MagicMock

import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.database.db import QolsysDB


@pytest.fixture
def db() -> QolsysDB:
    db = QolsysDB(MagicMock())
    for zone_id in ("1", "2"):
        db.table_sensor.insert({"_id": zone_id, "zoneid": zone_id, "sensorname": f"Zone {zone_id}", "sensorstatus": "Closed"})
    return db


def statuses(db: QolsysDB) -> dict[str, str]:
    return {zone.zone_id: zone.sensorstatus.value for zone in db.get_zones()}


def test_insert_existing_row_updates_received_columns(db: QolsysDB) -> None:
    db.table_sensor.insert({"_id": "1", "sensorstatus": "Open"})

    zones = db.get_zones()
    assert len(zones) == 2
    assert zones[0].sensorstatus.value == "Open"
    assert zones[0].sensorname == "Zone 1"  # not received, so kept


def test_insert_existing_row_without_other_columns_keeps_it(db: QolsysDB, caplog: pytest.LogCaptureFixture) -> None:
    db.table_sensor.insert({"_id": "1"})

    assert caplog.text == ""
    assert statuses(db) == {"1": "Closed", "2": "Closed"}


def test_insert_rows_without_id_are_all_kept(db: QolsysDB) -> None:
    db.table_sensor.insert({"zoneid": "3", "sensorstatus": "Open"})
    db.table_sensor.insert({"zoneid": "4", "sensorstatus": "Closed"})

    assert statuses(db) == {"1": "Closed", "2": "Closed", "3": "Open", "4": "Closed"}


@pytest.mark.parametrize("arguments", ["[1]", ["1"]], ids=["firmware 4.4.1", "firmware 4.6.1"])
def test_update_and_delete_selection_arguments(db: QolsysDB, arguments: list[str] | str) -> None:
    db.table_sensor.update("zoneid=?", arguments, {"sensorstatus": "Open"})
    assert statuses(db) == {"1": "Open", "2": "Closed"}

    db.table_sensor.delete("zoneid=?", arguments)
    assert statuses(db) == {"2": "Closed"}


@pytest.mark.parametrize("arguments", ["[]", ["1"], None])
def test_update_selection_without_placeholder(db: QolsysDB, arguments: list[str] | str | None) -> None:
    db.table_sensor.update("zoneid='1'", arguments, {"sensorstatus": "Open"})

    assert statuses(db) == {"1": "Open", "2": "Closed"}


@pytest.mark.parametrize("content", [None, {}, {"new_column": "x"}])
def test_update_without_known_column_is_skipped(
    db: QolsysDB, caplog: pytest.LogCaptureFixture, content: dict[str, str] | None
) -> None:
    db.table_sensor.update("zoneid=?", ["1"], content)

    assert statuses(db) == {"1": "Closed", "2": "Closed"}
    assert "SQL operation failed" not in caplog.text
    assert ("New column found" in caplog.text) is bool(content)


def test_alarm_type_with_long_partition_id(db: QolsysDB) -> None:
    db.table_alarmedsensor.insert({"_id": "1", "partition_id": "10", "sgroup": "burglary"})

    assert db.get_alarm_type("10") == ["burglary"]


@pytest.mark.parametrize("database", [None, [], {}])
async def test_empty_sync_keeps_existing_state(caplog: pytest.LogCaptureFixture, database: Any) -> None:
    panel = QolsysController().panel
    sensor = {"_id": "1", "zoneid": "1", "sensorname": "Door", "sensorstatus": "Closed", "partition_id": "0"}
    await panel.load_database([{"uri": panel.db.table_sensor.uri, "resultSet": [sensor]}])
    assert len(panel._controller.state.zones) == 1

    with caplog.at_level(logging.ERROR):
        await panel.load_database(database)

    assert len(panel._controller.state.zones) == 1
    assert "No Data Provided" in caplog.text


async def test_full_sync_removes_deleted_rows() -> None:
    panel = QolsysController().panel
    uri = panel.db.table_sensor.uri
    rows = [{"_id": i, "zoneid": i, "sensorname": i, "sensorstatus": "Closed", "partition_id": "0"} for i in ("1", "2")]
    await panel.load_database([{"uri": uri, "resultSet": rows}])

    await panel.load_database([{"uri": uri, "resultSet": rows[:1]}])

    assert [zone.zone_id for zone in panel._controller.state.zones] == ["1"]


def test_column_name_with_spaces(db: QolsysDB) -> None:
    column = "History Bypass Event"

    def rows() -> list[tuple[str, str]]:
        return db.cursor.execute(f'SELECT device, "{column}" FROM history').fetchall()

    db.table_history.insert({"_id": "1", "device": "Door", column: "a"})
    assert rows() == [("Door", "a")]

    db.table_history.insert({"_id": "1", column: "b"})
    assert rows() == [("Door", "b")]

    db.table_history.update("_id=?", ["1"], {column: "c"})
    assert rows() == [("Door", "c")]


async def test_sync_updates_scene_name() -> None:
    panel = QolsysController().panel
    uri = panel.db.table_scene.uri
    for name in ("Night", "Bedtime"):
        await panel.load_database([{"uri": uri, "resultSet": [{"_id": "1", "scene_id": "1", "name": name}]}])

    assert [scene.name for scene in panel._controller.state.scenes] == ["Bedtime"]
