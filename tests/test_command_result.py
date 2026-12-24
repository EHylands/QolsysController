"""A command the panel refuses, or cannot be run, must not be reported as a success."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import AsyncMock

import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.enum_qolsys import ControllerState, PartitionArmingType, PartitionSystemStatus
from qolsys_controller.errors import CommandExecutionError
from qolsys_controller.mqtt_bridge.bridge import MqttBridge
from qolsys_controller.mqtt_bridge.client import MqttBridgeClient
from qolsys_controller.mqtt_command import MQTTCommand_Automation, MQTTCommand_ZWave

SUCCESS = {"responseStatus": "success"}
REFUSED = {"responseStatus": "failure"}


@pytest.fixture
def controller() -> QolsysController:
    controller = QolsysController()
    controller._controller_state = ControllerState.CONNECTED
    controller.settings.check_user_code_on_disarm = False
    db = controller.panel.db
    row = {"_id": "1", "partition_id": "0", "name": "Home"}
    controller.panel.parse_iq2meid_message(
        {"eventName": "dbChanged", "dbOperation": "insert", "uri": db.table_partition.uri, "contentValues": row}
    )
    return controller


def answer(controller: QolsysController, *responses: dict[str, Any]) -> AsyncMock:
    wait = AsyncMock(side_effect=responses)
    cast("Any", controller.mqtt_command_queue).wait_for_response = wait
    return wait


async def test_refused_panel_command_raises(controller: QolsysController) -> None:
    answer(controller, REFUSED)

    with pytest.raises(CommandExecutionError, match="failure"):
        await controller.commands.panel.arm("0", PartitionArmingType.ARM_AWAY)


@pytest.mark.parametrize("response", [SUCCESS, {}])
async def test_accepted_panel_command_returns_response(controller: QolsysController, response: dict[str, Any]) -> None:
    answer(controller, response)

    assert await controller.commands.panel.arm("0", PartitionArmingType.ARM_AWAY) == response


async def test_refused_automation_command_raises(controller: QolsysController) -> None:
    answer(controller, REFUSED)

    with pytest.raises(CommandExecutionError):
        await MQTTCommand_Automation(controller, 1, 0, 5, "status_Locked").send_command()


async def test_refused_zwave_command_does_not_raise(controller: QolsysController) -> None:
    answer(controller, REFUSED)

    assert await MQTTCommand_ZWave(controller, "1", "0", [0x25, 0x02]).send_command() == REFUSED


async def test_disarm_is_sent_when_ui_delay_is_refused(controller: QolsysController) -> None:
    partition = controller.state.partition("0")
    assert partition is not None
    partition.system_status = PartitionSystemStatus.ARM_AWAY
    wait = answer(controller, REFUSED, SUCCESS)

    assert await controller.commands.panel.disarm("0") == SUCCESS
    assert wait.await_count == 2


@pytest.mark.parametrize(
    ("payload", "response", "error"),
    [
        ({"command": "EXECUTE_SCENE", "scene_id": 99}, SUCCESS, "scene_not_found"),
        ({"command": "EXECUTE_SCENE", "scene_id": 0}, SUCCESS, "scene_not_found"),
        ({"command": "NOPE"}, SUCCESS, "invalid_panel_command"),
        ({"command": "PANEL_SPEAK", "message": "hello"}, REFUSED, "command_refused"),
        ({"command": "PANEL_SPEAK", "message": "hello"}, SUCCESS, None),
    ],
)
async def test_bridge_reply(
    controller: QolsysController, payload: dict[str, Any], response: dict[str, Any], error: str | None
) -> None:
    answer(controller, response)
    bridge = MqttBridge(controller)
    client = MqttBridgeClient(bridge)
    publish = AsyncMock()
    client._client = cast("Any", SimpleNamespace(publish=publish))

    async def messages() -> Any:
        data = json.dumps({**payload, "response_topic": "reply"}).encode()
        yield SimpleNamespace(topic=SimpleNamespace(matches=lambda topic: topic == bridge.panel_command_topic), payload=data)

    await client._listener(cast("Any", SimpleNamespace(messages=messages())))

    assert publish.await_count == 1
    call = publish.await_args_list[0]
    reply = json.loads(call.kwargs["payload"] if "payload" in call.kwargs else call.args[1])
    assert reply["success"] is (error is None)
    assert reply.get("error") == error
