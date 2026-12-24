"""A command sent while the panel is disconnected must fail at once, not after the timeout."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import AsyncMock

import aiomqtt
import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.enum_qolsys import ControllerState, PartitionArmingType, PartitionError, QolsysNotification
from qolsys_controller.errors import QolsysMqttError


class PanelClient:
    """A panel connection that answers every command until it is dropped."""

    def __init__(self, controller: QolsysController) -> None:
        self.controller = controller
        self.dropped = asyncio.Event()
        self.messages = self._messages()

    async def __aenter__(self) -> PanelClient:
        return self

    async def __aexit__(self, *args: object) -> None:
        pass

    async def subscribe(self, topic: str, qos: int) -> None:
        pass

    async def publish(self, topic: str, payload: str, *args: Any, **kwargs: Any) -> None:
        response = {"requestID": json.loads(payload)["requestID"], "responseStatus": "success"}
        await self.controller.mqtt_command_queue.handle_response(response)

    async def _messages(self) -> AsyncIterator[SimpleNamespace]:
        await self.dropped.wait()
        raise aiomqtt.MqttError("disconnected")
        yield


@pytest.fixture
def controller() -> QolsysController:
    controller = QolsysController()
    controller._is_configured = True
    controller.settings.check_user_code_on_disarm = False
    row = {"_id": "1", "partition_id": "0", "name": "Home"}
    uri = controller.panel.db.table_partition.uri
    controller.panel.parse_iq2meid_message(
        {"eventName": "dbChanged", "dbOperation": "insert", "uri": uri, "contentValues": row}
    )
    return controller


@pytest.mark.parametrize("command", ["arm", "disarm"])
async def test_command_fails_at_once_when_not_connected(controller: QolsysController, command: str) -> None:
    partition = controller.state.partition("0")
    assert partition is not None

    async with asyncio.timeout(1):
        with pytest.raises(QolsysMqttError, match="Not connected"):
            await (partition.arm(PartitionArmingType.ARM_AWAY) if command == "arm" else partition.disarm())

    assert partition.last_error == PartitionError.PANEL_DISCONNECTED
    assert controller._mqtt_publish_queue.empty()


async def wait_for_state(controller: QolsysController, state: ControllerState) -> None:
    while controller.controller_state != state:
        await asyncio.sleep(0)


async def test_commands_follow_the_connection(controller: QolsysController) -> None:
    client = PanelClient(controller)

    async def open_transport() -> PanelClient:
        return client

    cast("Any", controller).mqtt_open_transport_task = open_transport
    task = asyncio.create_task(controller.run_supervised())
    try:
        async with asyncio.timeout(1):
            await wait_for_state(controller, ControllerState.CONNECTING)
            response = await controller.commands.panel.arm("0", PartitionArmingType.ARM_AWAY)
            assert response is not None and response["responseStatus"] == "success"

            client.dropped.set()
            await wait_for_state(controller, ControllerState.RECONNECTING)
            with pytest.raises(QolsysMqttError, match="Not connected"):
                await controller.commands.panel.arm("0", PartitionArmingType.ARM_AWAY)
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


async def test_panel_going_offline_starts_reconnect(controller: QolsysController, monkeypatch: pytest.MonkeyPatch) -> None:
    client = PanelClient(controller)
    delays: list[float] = []
    statuses: list[bool] = []
    real_sleep = asyncio.sleep

    async def sleep(delay: float) -> None:
        delays.append(delay)
        await real_sleep(0)

    monkeypatch.setattr(asyncio, "sleep", sleep)
    controller.state.register(QolsysNotification.PANEL_STATUS_UPDATE, lambda event: statuses.append(event.data["connected"]))
    transport = AsyncMock(side_effect=[client, asyncio.CancelledError])
    cast("Any", controller).mqtt_open_transport_task = transport
    cast("Any", controller).mqtt_initialize_session_task = AsyncMock()
    cast("Any", controller).mqtt_ping_task = AsyncMock()
    cast("Any", controller).mqtt_zwave_meter_update = AsyncMock()

    task = asyncio.create_task(controller.run_supervised())
    async with asyncio.timeout(1):
        while controller.controller_state != ControllerState.CONNECTED:
            await real_sleep(0)
        controller.panel.parse_iq2meid_message({"eventName": "primaryDisconnect"})
        await asyncio.gather(task, return_exceptions=True)

    assert statuses == [True, False]
    assert delays == [2, 10]  # session startup, then the wait before reconnecting
    assert transport.await_count == 2
