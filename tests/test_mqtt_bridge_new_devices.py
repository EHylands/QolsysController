"""Zones, partitions, devices and scenes added after startup must be published by the bridge."""

from __future__ import annotations

from typing import Any

import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.enum_qolsys import QolsysNotification
from qolsys_controller.mqtt_bridge.bridge import MqttBridge
from qolsys_controller.mqtt_bridge.client import MqttBridgeClient
from qolsys_controller.observable import Event
from qolsys_controller.scene import QolsysScene


@pytest.fixture
def controller() -> QolsysController:
    return QolsysController()


@pytest.fixture
def client(controller: QolsysController) -> MqttBridgeClient:
    client = MqttBridgeClient(MqttBridge(controller))
    client._register_events()
    return client


def published(client: MqttBridgeClient) -> list[Event]:
    return [client._queue.get_nowait() for _ in range(client._queue.qsize())]


def send(controller: QolsysController, op: str, uri: str, values: dict[str, Any], **fields: Any) -> None:
    controller.panel.parse_iq2meid_message(
        {"eventName": "dbChanged", "dbOperation": op, "uri": uri, "contentValues": values, **fields}
    )


def add_zone(controller: QolsysController, zone_id: str) -> None:
    row = {"_id": zone_id, "zoneid": zone_id, "sensorname": "Door", "sensorstatus": "Closed", "partition_id": "0"}
    send(controller, "insert", controller.panel.db.table_sensor.uri, row)


def open_zone(controller: QolsysController, zone_id: str) -> None:
    values = {"zoneid": zone_id, "sensorstatus": "Open"}
    send(controller, "update", controller.panel.db.table_sensor.uri, values, selection="zoneid=?", selectionArgs=[zone_id])


def test_new_zone_is_published_and_then_updated(controller: QolsysController, client: MqttBridgeClient) -> None:
    add_zone(controller, "1")
    (added,) = published(client)
    assert added.type == QolsysNotification.ZONE_UPDATE
    assert added.data["id"] == 1

    # A second new zone registers everything again: the first one must still publish once
    add_zone(controller, "2")
    published(client)

    open_zone(controller, "1")
    (updated,) = published(client)
    assert updated.type == QolsysNotification.ZONE_UPDATE
    assert updated.data["id"] == 1


def test_new_partition_is_published(controller: QolsysController, client: MqttBridgeClient) -> None:
    send(controller, "insert", controller.panel.db.table_partition.uri, {"_id": "1", "partition_id": "0", "name": "Home"})
    assert [event.type for event in published(client)] == [QolsysNotification.PARTITION_UPDATE]

    partition = controller.state.partition("0")
    assert partition is not None
    partition.name = "House"
    assert [event.type for event in published(client)] == [QolsysNotification.PARTITION_UPDATE]


def test_new_automation_device_is_published(controller: QolsysController, client: MqttBridgeClient) -> None:
    row = {"_id": "1", "device_id": "5", "name": "Garage", "func_list": "[]"}
    send(controller, "insert", controller.panel.db.table_virtual_device.uri, row)
    assert [event.type for event in published(client)] == [QolsysNotification.AUTOMATION_UPDATE]

    device = controller.state.automation_device("5")
    assert device is not None
    device.notify(Event(QolsysNotification.AUTOMATION_UPDATE, device, device.to_dict_event()))
    assert [event.type for event in published(client)] == [QolsysNotification.AUTOMATION_UPDATE]


def test_new_scene_is_published(controller: QolsysController, client: MqttBridgeClient) -> None:
    controller.state.scene_add(QolsysScene({"_id": "1", "scene_id": "3", "name": "Night"}))

    assert [event.type for event in published(client)] == [QolsysNotification.SCENE_UPDATE]
