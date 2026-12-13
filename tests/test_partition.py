"""Tests for QolsysPartition — alarm type mapping and updates."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from qolsys_controller.enum_qolsys import (
    PartitionAlarmState,
    PartitionAlarmType,
    PartitionQuickExitState,
    PartitionSystemStatus,
    QolsysNotification,
)
from qolsys_controller.observable import Event
from qolsys_controller.panel import QolsysPanel
from qolsys_controller.partition import QolsysPartition
from qolsys_controller.state import QolsysState

PARTITION_URI = "content://com.qolsys.qolsysprovider.PartitionContentProvider/partition"
SETTINGS_URI = "content://com.qolsys.qolsysprovider.QolsysSettingsProvider/qolsyssettings"
STATE_URI = "content://com.qolsys.qolsysprovider.StateContentProvider/state"
ALARMED_SENSOR_URI = "content://com.qolsys.qolsysprovider.AlarmedSensorProvider/alarmedsensor"


def _make_partition(**overrides: object) -> QolsysPartition:
    partition_dict = {"partition_id": "0", "name": "Home", "devices": ""}
    settings_dict = {
        "SYSTEM_STATUS": "DISARM",
        "SYSTEM_STATUS_CHANGED_TIME": "",
        "EXIT_SOUNDS": "ON",
        "ENTRY_DELAYS": "ON",
    }
    partition_dict.update(overrides.get("partition", {}))  # type: ignore[call-overload]
    settings_dict.update(overrides.get("settings", {}))  # type: ignore[call-overload]
    return QolsysPartition(
        MagicMock(),  # controller
        partition_dict,
        settings_dict,
        alarm_state=overrides.get("alarm_state", PartitionAlarmState.NONE),  # type: ignore[arg-type]
        alarm_type_array=overrides.get("alarm_types", []),  # type: ignore[arg-type]
        quick_exit_state=overrides.get("quick_exit_state", PartitionQuickExitState.NONE),  # type: ignore[arg-type]
    )


class TestAlarmTypeMapping:
    def test_glass_break_maps_to_police(self) -> None:
        partition = _make_partition()
        partition.append_alarm_type([PartitionAlarmType.GLASS_BREAK])
        assert PartitionAlarmType.POLICE_EMERGENCY in partition.alarm_type_array

    def test_smoke_heat_maps_to_fire(self) -> None:
        partition = _make_partition()
        partition.append_alarm_type([PartitionAlarmType.SMOKE_HEAT])
        assert PartitionAlarmType.FIRE_EMERGENCY in partition.alarm_type_array

    def test_duplicate_alarm_types_deduped(self) -> None:
        partition = _make_partition()
        partition.append_alarm_type([PartitionAlarmType.GLASS_BREAK, PartitionAlarmType.ENTRY_EXIT_NORMAL_DELAY])
        assert partition.alarm_type_array.count(PartitionAlarmType.POLICE_EMERGENCY) == 1


class TestPartitionUpdate:
    def test_update_system_status(self) -> None:
        partition = _make_partition()
        partition.update_settings({"SYSTEM_STATUS": "ARM-STAY"})
        assert partition.system_status == PartitionSystemStatus.ARM_STAY

    def test_update_wrong_partition_ignored(self) -> None:
        partition = _make_partition()
        partition.update_partition({"partition_id": "99", "name": "Hacked"})
        assert partition.name == "Home"


class TestConstructWithActiveAlarm:
    """Regression for #124: building a partition while the panel is in alarm must not raise."""

    @pytest.mark.parametrize("alarm_type", list(PartitionAlarmType))
    def test_construct_with_each_alarm_type(self, alarm_type: PartitionAlarmType) -> None:
        partition = _make_partition(alarm_state=PartitionAlarmState.ALARM, alarm_types=[alarm_type])
        assert len(partition.alarm_type_array) == 1

    def test_construct_maps_and_dedupes_alarm_types(self) -> None:
        partition = _make_partition(
            alarm_state=PartitionAlarmState.ALARM,
            alarm_types=[PartitionAlarmType.GLASS_BREAK, PartitionAlarmType.SMOKE_HEAT, PartitionAlarmType.SHOCK],
        )
        assert partition.alarm_type_array == [PartitionAlarmType.POLICE_EMERGENCY, PartitionAlarmType.FIRE_EMERGENCY]

    @pytest.mark.parametrize("quick_exit_state", list(PartitionQuickExitState))
    def test_construct_with_alarm_keeps_quick_exit_state(self, quick_exit_state: PartitionQuickExitState) -> None:
        partition = _make_partition(
            alarm_state=PartitionAlarmState.ALARM,
            alarm_types=[PartitionAlarmType.POLICE_EMERGENCY],
            quick_exit_state=quick_exit_state,
        )
        assert partition.quick_exit_state == quick_exit_state
        assert partition.quick_exit_delay == 0
        assert partition.quick_exit_start_time == 0

    def test_init_notification_carries_full_state(self) -> None:
        # append_alarm_type() notifies from __init__, so to_dict_event() runs before the
        # constructor returns: every attribute it reads must already be assigned.
        with patch.object(QolsysPartition, "notify") as notify:
            _make_partition(
                alarm_state=PartitionAlarmState.ALARM,
                alarm_types=[PartitionAlarmType.ENTRY_EXIT_NORMAL_DELAY],
                quick_exit_state=PartitionQuickExitState.STARTED,
            )

        notify.assert_called_once()
        event: Event = notify.call_args.args[0]
        assert event.type == QolsysNotification.PARTITION_UPDATE
        assert event.data["state"]["alarm_state"] == "alarm"
        assert event.data["state"]["alarm_array"] == ["police_emergency"]
        assert event.data["state"]["quick_exit_state"] == PartitionQuickExitState.STARTED.value
        assert event.data["state"]["last_error"] == "None"

    def test_construct_without_alarm_does_not_notify(self) -> None:
        with patch.object(QolsysPartition, "notify") as notify:
            _make_partition()
        notify.assert_not_called()


def _panel_database(
    alarm_sgroups: list[str],
    alarm_state: str = "Alarm",
    system_status: str = "ARM-AWAY",
    quick_exit_state: str = "None",
) -> list[dict[str, Any]]:
    """Minimal iq2meid database dump for partition 0, as received on (re)connect."""
    return [
        {"uri": PARTITION_URI, "resultSet": [{"_id": "1", "partition_id": "0", "name": "Home", "devices": ""}]},
        {
            "uri": SETTINGS_URI,
            "resultSet": [
                {"_id": "1", "partition_id": "0", "name": "SYSTEM_STATUS", "value": system_status},
                {"_id": "2", "partition_id": "0", "name": "EXIT_SOUNDS", "value": "ON"},
                {"_id": "3", "partition_id": "0", "name": "ENTRY_DELAYS", "value": "ON"},
            ],
        },
        {
            "uri": STATE_URI,
            "resultSet": [
                {"_id": "1", "partition_id": "0", "name": "ALARM_STATE", "value": alarm_state},
                {"_id": "2", "partition_id": "0", "name": "QUICK_EXIT_STATE", "value": quick_exit_state},
            ],
        },
        {
            "uri": ALARMED_SENSOR_URI,
            "resultSet": [
                {"_id": str(i), "partition_id": "0", "zone_id": str(i), "sgroup": sgroup}
                for i, sgroup in enumerate(alarm_sgroups, start=1)
            ],
        },
    ]


def _make_panel() -> tuple[QolsysPanel, QolsysState]:
    controller = MagicMock()
    controller.state = QolsysState(controller)
    return QolsysPanel(controller), controller.state


class TestReconnectDuringAlarm:
    """Regression for #124: loading the panel database while an alarm is active."""

    async def test_connect_while_in_alarm_adds_partition(self) -> None:
        panel, state = _make_panel()
        added = MagicMock()
        state.register(QolsysNotification.PARTITION_ADD, added)

        await panel.load_database(_panel_database(["entryexitdelay", "smoke_heat"]))

        partition = state.partition("0")
        assert partition is not None
        assert partition.alarm_state == PartitionAlarmState.ALARM
        assert partition.alarm_type_array == [PartitionAlarmType.POLICE_EMERGENCY, PartitionAlarmType.FIRE_EMERGENCY]
        added.assert_called_once()

    async def test_reconnect_while_in_alarm_updates_existing_partition(self) -> None:
        panel, state = _make_panel()
        await panel.load_database(_panel_database([], alarm_state="None"))
        partition = state.partition("0")
        assert partition is not None
        updated = MagicMock()
        partition.register(QolsysNotification.PARTITION_UPDATE, updated)

        await panel.load_database(_panel_database(["glassbreak"]))

        assert state.partition("0") is partition
        assert partition.alarm_state == PartitionAlarmState.ALARM
        assert partition.alarm_type_array == [PartitionAlarmType.POLICE_EMERGENCY]
        updated.assert_called()

    async def test_reconnect_after_alarm_cleared(self) -> None:
        panel, state = _make_panel()
        await panel.load_database(_panel_database(["glassbreak"]))

        await panel.load_database(_panel_database([], alarm_state="None"))

        partition = state.partition("0")
        assert partition is not None
        assert partition.alarm_type_array == []


class TestUnknownPanelValues:
    """Values the enums don't know yet must degrade to UNKNOWN/EMPTY instead of stopping the controller."""

    def test_construct_with_unknown_system_status(self, caplog: pytest.LogCaptureFixture) -> None:
        partition = _make_partition(settings={"SYSTEM_STATUS": "ARM-SOMETHING-NEW"})
        assert partition.system_status == PartitionSystemStatus.UNKNOWN
        assert "unknown SYSTEM_STATUS: ARM-SOMETHING-NEW" in caplog.text

    async def test_reconnect_with_unknown_alarm_type(self, caplog: pytest.LogCaptureFixture) -> None:
        panel, state = _make_panel()

        await panel.load_database(_panel_database(["somenewsensorgroup", "smoke_heat"]))

        partition = state.partition("0")
        assert partition is not None
        # Unknown sgroup falls back to EMPTY, which maps to Police Emergency (same as the live update path)
        assert partition.alarm_type_array == [PartitionAlarmType.POLICE_EMERGENCY, PartitionAlarmType.FIRE_EMERGENCY]
        assert "PLEASE REPORT: Unknown alarm type: somenewsensorgroup" in caplog.text

    async def test_reconnect_with_unknown_alarm_state(self) -> None:
        panel, state = _make_panel()

        await panel.load_database(_panel_database(["glassbreak"], alarm_state="SomethingNew"))

        partition = state.partition("0")
        assert partition is not None
        assert partition.alarm_state == PartitionAlarmState.UNKNOWN
        assert partition.alarm_type_array == [PartitionAlarmType.POLICE_EMERGENCY]

    async def test_reconnect_with_unknown_quick_exit_state(self) -> None:
        panel, state = _make_panel()

        await panel.load_database(_panel_database(["glassbreak"], quick_exit_state="SomethingNew"))

        partition = state.partition("0")
        assert partition is not None
        assert partition.quick_exit_state == PartitionQuickExitState.UNKNOWN

    async def test_reconnect_with_unknown_system_status(self) -> None:
        panel, state = _make_panel()

        await panel.load_database(_panel_database(["glassbreak"], system_status="ARM-SOMETHING-NEW"))

        partition = state.partition("0")
        assert partition is not None
        assert partition.system_status == PartitionSystemStatus.UNKNOWN


def _db_changed(operation: str, uri: str, name: str, value: str) -> dict[str, Any]:
    """iq2meid dbChanged message for a partition 0 setting/state row."""
    return {
        "eventName": "dbChanged",
        "dbOperation": operation,
        "uri": uri,
        "contentValues": {"partition_id": "0", "name": name, "value": value},
        "selection": "name=? and partition_id=?",
        "selectionArgs": [name, "0"],
    }


class TestLiveUpdateUnknownValues:
    """A live panel update with a value the enums don't know must not escape the MQTT listen task."""

    @pytest.mark.parametrize("operation", ["update", "insert"])
    @pytest.mark.parametrize(
        ("uri", "name", "value", "attr", "expected"),
        [
            (SETTINGS_URI, "SYSTEM_STATUS", "ARM-STAY", "system_status", PartitionSystemStatus.ARM_STAY),
            (SETTINGS_URI, "SYSTEM_STATUS", "ARM-SOMETHING-NEW", "system_status", PartitionSystemStatus.UNKNOWN),
            (STATE_URI, "ALARM_STATE", "Alarm", "alarm_state", PartitionAlarmState.ALARM),
            (STATE_URI, "ALARM_STATE", "SomethingNew", "alarm_state", PartitionAlarmState.UNKNOWN),
        ],
    )
    async def test_partition_value_from_live_update(
        self,
        caplog: pytest.LogCaptureFixture,
        operation: str,
        uri: str,
        name: str,
        value: str,
        attr: str,
        expected: PartitionSystemStatus | PartitionAlarmState,
    ) -> None:
        panel, state = _make_panel()
        await panel.load_database(_panel_database([], alarm_state="None", system_status="DISARM"))
        partition = state.partition("0")
        assert partition is not None

        panel.parse_iq2meid_message(_db_changed(operation, uri, name, value))

        assert getattr(partition, attr) == expected
        if expected.name == "UNKNOWN":
            assert f"unknown {name}: {value}" in caplog.text
