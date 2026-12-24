"""Zones must be sorted by number, not as text."""

from __future__ import annotations

from qolsys_controller.controller import QolsysController


def test_zones_are_sorted_by_number() -> None:
    controller = QolsysController()
    for zone_id in ("10", "2", "1", "3"):
        row = {"_id": zone_id, "zoneid": zone_id, "sensorname": "Door", "sensorstatus": "Closed", "partition_id": "0"}
        controller.panel.parse_iq2meid_message(
            {
                "eventName": "dbChanged",
                "dbOperation": "insert",
                "uri": controller.panel.db.table_sensor.uri,
                "contentValues": row,
            }
        )

    assert [zone.zone_id for zone in controller.state.zones] == ["1", "2", "3", "10"]
