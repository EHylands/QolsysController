"""MQTT bridge automation commands: cover stop and thermostat mode support checks."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock

import pytest

from qolsys_controller.automation.service_cover import CoverService
from qolsys_controller.automation.service_thermostat import ThermostatService
from qolsys_controller.enum_qolsys import QolsysFanMode, QolsysHvacMode
from qolsys_controller.mqtt_bridge.client import MqttBridgeClient


def _make_client(service: MagicMock) -> tuple[MqttBridgeClient, AsyncMock]:
    device = SimpleNamespace(service_get=lambda service_cls, endpoint: service)
    controller = SimpleNamespace(
        state=SimpleNamespace(automation_device=lambda virtual_node_id: device if virtual_node_id == "8" else None),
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
            "virtual_node_id": 8,
            "endpoint": 0,
            **extra,
        }
    )


def _published_response(publish: AsyncMock) -> dict[str, Any]:
    publish.assert_awaited_once()
    assert publish.await_args is not None
    call = publish.await_args
    payload = call.kwargs.get("payload", call.args[1] if len(call.args) > 1 else None)
    return cast("dict[str, Any]", json.loads(payload))


def _assert_not_supported(publish: AsyncMock) -> None:
    response = _published_response(publish)
    assert response["success"] is False
    assert response["error"] == "operation_not_supported_by_service"


def _thermostat(hvac_modes: list[QolsysHvacMode], fan_modes: list[QolsysFanMode] | None = None) -> MagicMock:
    service = MagicMock(spec=ThermostatService)
    service.hvac_modes = hvac_modes
    service.fan_modes = fan_modes or []
    return service


async def test_cover_stop_calls_service_stop() -> None:
    service = MagicMock(spec=CoverService)
    service.supports_stop.return_value = True
    client, publish = _make_client(service)

    await client._handle_automation_command("8", _payload("COVER_STOP"))

    service.stop.assert_awaited_once()
    assert _published_response(publish) == {"success": True, "command_id": "cmd-1"}


async def test_cover_stop_unsupported_publishes_error() -> None:
    service = MagicMock(spec=CoverService)
    service.supports_stop.return_value = False
    client, publish = _make_client(service)

    await client._handle_automation_command("8", _payload("COVER_STOP"))

    service.stop.assert_not_awaited()
    _assert_not_supported(publish)


async def test_thermostat_mode_supported_is_set() -> None:
    service = _thermostat([QolsysHvacMode.OFF, QolsysHvacMode.HEAT])
    client, publish = _make_client(service)

    await client._handle_automation_command("8", _payload("THERMOSTAT_MODE", mode="HEAT"))

    service.set_hvac_mode.assert_awaited_once_with(QolsysHvacMode.HEAT)
    assert _published_response(publish) == {"success": True, "command_id": "cmd-1"}


async def test_thermostat_mode_unsupported_publishes_error() -> None:
    service = _thermostat([QolsysHvacMode.OFF, QolsysHvacMode.HEAT])
    client, publish = _make_client(service)

    await client._handle_automation_command("8", _payload("THERMOSTAT_MODE", mode="COOL"))

    service.set_hvac_mode.assert_not_awaited()
    _assert_not_supported(publish)


@pytest.mark.parametrize(
    ("command", "supported_mode", "unsupported_mode"),
    [
        ("THERMOSTAT_HEAT", QolsysHvacMode.HEAT, QolsysHvacMode.COOL),
        ("THERMOSTAT_COOL", QolsysHvacMode.COOL, QolsysHvacMode.HEAT),
    ],
)
async def test_thermostat_setpoint_requires_matching_mode(
    command: str, supported_mode: QolsysHvacMode, unsupported_mode: QolsysHvacMode
) -> None:
    service = _thermostat([supported_mode])
    client, publish = _make_client(service)

    await client._handle_automation_command("8", _payload(command, temperature=21))

    service.set_temperature.assert_awaited_once_with(21, supported_mode)
    assert _published_response(publish) == {"success": True, "command_id": "cmd-1"}

    service = _thermostat([unsupported_mode])
    client, publish = _make_client(service)

    await client._handle_automation_command("8", _payload(command, temperature=21))

    service.set_temperature.assert_not_awaited()
    _assert_not_supported(publish)


async def test_thermostat_fan_mode_supported_is_set() -> None:
    service = _thermostat([QolsysHvacMode.HEAT], [QolsysFanMode.FAN_AUTO, QolsysFanMode.FAN_ON])
    client, publish = _make_client(service)

    await client._handle_automation_command("8", _payload("THERMOSTAT_FAN_MODE", fan_mode="FAN_ON"))

    service.set_fan_mode.assert_awaited_once_with(QolsysFanMode.FAN_ON)
    assert _published_response(publish) == {"success": True, "command_id": "cmd-1"}


async def test_thermostat_fan_mode_unsupported_publishes_error() -> None:
    service = _thermostat([QolsysHvacMode.HEAT], [QolsysFanMode.FAN_AUTO])
    client, publish = _make_client(service)

    await client._handle_automation_command("8", _payload("THERMOSTAT_FAN_MODE", fan_mode="FAN_ON"))

    service.set_fan_mode.assert_not_awaited()
    _assert_not_supported(publish)
