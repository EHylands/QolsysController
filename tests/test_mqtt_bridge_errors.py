"""A failed bridge command must be answered and must not stop the listener."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import AsyncMock

import aiomqtt
import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.enum_qolsys import ControllerState
from qolsys_controller.errors import QolsysMqttError, QolsysOperationTimeoutError
from qolsys_controller.mqtt_bridge.bridge import MqttBridge
from qolsys_controller.mqtt_bridge.client import MqttBridgeClient

USER_CODE = "987654"
DISARM = {"command": "DISARM", "partition_id": 0, "user_code": USER_CODE, "command_id": "bad", "response_topic": "reply"}
SPEAK = {"command": "PANEL_SPEAK", "message": "hello", "command_id": "good", "response_topic": "reply"}


class Bridge:
    """A bridge client connected to a fake broker, with one partition."""

    def __init__(self) -> None:
        self.controller = QolsysController()
        self.controller._controller_state = ControllerState.CONNECTED
        self.controller.settings.check_user_code_on_disarm = True
        db = self.controller.panel.db
        row = {"_id": "1", "partition_id": "0", "name": "Home"}
        self.controller.panel.parse_iq2meid_message(
            {"eventName": "dbChanged", "dbOperation": "insert", "uri": db.table_partition.uri, "contentValues": row}
        )
        self.send_command = AsyncMock(return_value={})
        cast("Any", self.controller.mqtt_command_queue).wait_for_response = self.send_command
        self.bridge = MqttBridge(self.controller)
        self.client = MqttBridgeClient(self.bridge)
        self.publish = AsyncMock()
        self.client._client = cast("Any", SimpleNamespace(publish=self.publish))

    async def listen(self, *messages: tuple[str, Any]) -> None:
        async def stream() -> AsyncIterator[SimpleNamespace]:
            for topic, data in messages:
                yield SimpleNamespace(topic=aiomqtt.Topic(topic), payload=json.dumps(data).encode())

        await self.client._listener(cast("Any", SimpleNamespace(messages=stream())))

    @property
    def partition(self) -> str:
        return f"{self.bridge.partition_topic}/0/command"

    @property
    def panel(self) -> str:
        return self.bridge.panel_command_topic

    @property
    def replies(self) -> list[dict[str, Any]]:
        calls = self.publish.await_args_list
        return [json.loads(call.kwargs["payload"] if "payload" in call.kwargs else call.args[1]) for call in calls]


@pytest.fixture
def bridge() -> Bridge:
    return Bridge()


async def test_wrong_user_code_is_answered(bridge: Bridge, caplog: pytest.LogCaptureFixture) -> None:
    await bridge.listen((bridge.partition, DISARM), (bridge.panel, SPEAK))

    failure, success = bridge.replies
    assert (failure["success"], failure["error"], failure["command_id"]) == (False, "invalid_user_code", "bad")
    assert (success["success"], success["command_id"]) == (True, "good")
    assert USER_CODE not in caplog.text


@pytest.mark.parametrize(
    ("exception", "error"),
    [
        (QolsysOperationTimeoutError(), "panel_timeout"),
        (QolsysMqttError(), "panel_disconnected"),
        (ValueError("unexpected"), "command_failed"),
    ],
)
async def test_failed_panel_command_is_answered(bridge: Bridge, exception: Exception, error: str) -> None:
    bridge.send_command.side_effect = [exception, {}]

    await bridge.listen((bridge.panel, {**SPEAK, "command_id": "bad"}), (bridge.panel, SPEAK))

    failure, success = bridge.replies
    assert (failure["success"], failure["error"], failure["command_id"]) == (False, error, "bad")
    assert success["success"] is True


@pytest.mark.parametrize("payload", [[], "text", 5, None, {"command": 5}])
async def test_malformed_payload_is_skipped(bridge: Bridge, payload: Any) -> None:
    await bridge.listen((bridge.partition, payload), (bridge.panel, payload), (bridge.panel, SPEAK))

    assert bridge.replies == [{"success": True, "command_id": "good"}]


async def test_invalid_response_topic_is_skipped(bridge: Bridge) -> None:
    bridge.publish.side_effect = [ValueError("invalid topic"), ValueError("invalid topic"), None]

    await bridge.listen((bridge.panel, {**SPEAK, "response_topic": "bad/#"}), (bridge.panel, SPEAK))

    assert bridge.publish.await_count == 3


@pytest.mark.parametrize("command", [DISARM, SPEAK])
async def test_lost_broker_connection_still_reconnects(bridge: Bridge, command: dict[str, Any]) -> None:
    bridge.publish.side_effect = aiomqtt.MqttError("disconnected")
    topic = bridge.partition if command is DISARM else bridge.panel

    with pytest.raises(aiomqtt.MqttError):
        await bridge.listen((topic, command))
