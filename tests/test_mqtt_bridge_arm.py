"""MQTT bridge partition commands: partition_id handling, arm options and zone bypass error responses."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import AsyncMock, _Call

import pytest

from qolsys_controller.enum_qolsys import PartitionArmingType
from qolsys_controller.errors import QolsysZoneBypassError
from qolsys_controller.mqtt_bridge.client import MqttBridgeClient

ARM_COMMANDS = [
    ("ARM_STAY", PartitionArmingType.ARM_STAY),
    ("ARM_AWAY", PartitionArmingType.ARM_AWAY),
    ("ARM_NIGHT", PartitionArmingType.ARM_NIGHT),
]


def _make_client(arm: AsyncMock, partition_id: str = "1") -> tuple[MqttBridgeClient, AsyncMock]:
    partition = SimpleNamespace(id=partition_id)
    controller = SimpleNamespace(
        commands=SimpleNamespace(panel=SimpleNamespace(arm=arm)),
        state=SimpleNamespace(partition=lambda requested_id: partition if requested_id == partition_id else None),
    )
    bridge = SimpleNamespace(_controller=controller, mqtt_qos=0)
    client = MqttBridgeClient(cast("Any", bridge))
    publish = AsyncMock()
    client._client = cast("Any", SimpleNamespace(publish=publish))
    return client, publish


def _payload(command: str, **extra: Any) -> str:
    return json.dumps(
        {
            "command": command,
            "command_id": "cmd-1",
            "response_topic": "response/topic",
            "partition_id": 1,
            **extra,
        }
    )


def _awaited_call(mock: AsyncMock) -> _Call:
    mock.assert_awaited_once()
    assert mock.await_args is not None
    return mock.await_args


def _published_response(publish: AsyncMock) -> dict[str, Any]:
    call = _awaited_call(publish)
    payload = call.kwargs.get("payload", call.args[1] if len(call.args) > 1 else None)
    return cast("dict[str, Any]", json.loads(payload))


@pytest.mark.parametrize(("command", "arming_type"), ARM_COMMANDS)
async def test_arm_zone_bypass_error_publishes_error_response(command: str, arming_type: PartitionArmingType) -> None:
    arm = AsyncMock(side_effect=QolsysZoneBypassError(["3", "7"]))
    client, publish = _make_client(arm)

    await client._handle_partition_command("1", _payload(command))

    assert _awaited_call(arm).args[1] == arming_type
    response = _published_response(publish)
    assert response["success"] is False
    assert response["error"] == "zone_bypass_error"
    assert response["open_zones"] == ["3", "7"]
    assert response["command_id"] == "cmd-1"


@pytest.mark.parametrize(("command", "arming_type"), ARM_COMMANDS)
async def test_arm_default_options(command: str, arming_type: PartitionArmingType) -> None:
    arm = AsyncMock(return_value={})
    client, publish = _make_client(arm)

    await client._handle_partition_command("1", _payload(command))

    call = _awaited_call(arm)
    assert call.args == ("1", arming_type)
    assert call.kwargs == {
        "user_code": "",
        "exit_sounds": True,
        "instant_arm": False,
        "entry_delay": True,
        "force_arm": False,
    }
    assert _published_response(publish) == {"success": True, "command_id": "cmd-1"}


@pytest.mark.parametrize(("command", "arming_type"), ARM_COMMANDS)
async def test_arm_options_reach_matching_panel_parameters(command: str, arming_type: PartitionArmingType) -> None:
    arm = AsyncMock(return_value={})
    client, _ = _make_client(arm)

    await client._handle_partition_command(
        "1",
        _payload(command, user_code="1234", exit_sounds=False, instant_arm=True, entry_delay=False, exit_delay=False),
    )

    call = _awaited_call(arm)
    assert call.args == ("1", arming_type)
    assert call.kwargs == {
        "user_code": "1234",
        "exit_sounds": False,
        "instant_arm": True,
        "entry_delay": False,
        "force_arm": False,
    }


@pytest.mark.parametrize(("command", "arming_type"), ARM_COMMANDS)
async def test_arm_passes_force_arm_to_panel(command: str, arming_type: PartitionArmingType) -> None:
    arm = AsyncMock(return_value={})
    client, publish = _make_client(arm)

    await client._handle_partition_command("1", _payload(command, force_arm=True))

    call = _awaited_call(arm)
    assert call.args[1] == arming_type
    assert call.kwargs["force_arm"] is True
    assert _published_response(publish) == {"success": True, "command_id": "cmd-1"}


@pytest.mark.parametrize("partition_id", [0, "0"])
async def test_partition_zero_command_is_handled(partition_id: int | str) -> None:
    arm = AsyncMock(return_value={})
    client, publish = _make_client(arm, partition_id="0")
    payload = json.loads(_payload("ARM_STAY"))
    payload["partition_id"] = partition_id

    await client._handle_partition_command("0", json.dumps(payload))

    assert _awaited_call(arm).args[0] == "0"
    assert _published_response(publish) == {"success": True, "command_id": "cmd-1"}


async def test_missing_partition_id_publishes_error_response() -> None:
    arm = AsyncMock(return_value={})
    client, publish = _make_client(arm)
    payload = json.loads(_payload("ARM_STAY"))
    del payload["partition_id"]

    await client._handle_partition_command(None, json.dumps(payload))

    arm.assert_not_awaited()
    response = _published_response(publish)
    assert response["success"] is False
    assert response["error"] == "invalid_partition_id"
