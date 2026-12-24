"""A broker that is down at startup must not stop the controller."""

from __future__ import annotations

import asyncio
from typing import Any, cast

import aiomqtt
import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.enum_qolsys import ControllerState
from qolsys_controller.mqtt_bridge.broker import MqttBridgeBroker
from qolsys_controller.mqtt_bridge.client import MqttBridgeClient


@pytest.fixture
def controller() -> QolsysController:
    controller = QolsysController()
    controller.settings.mqtt_bridge_enabled = True
    controller.settings.mqtt_bridge_broker_enabled = False
    controller.settings.mqtt_bridge_tls_enabled = False

    async def connected(reconnect: bool = True, start_pairing: bool = False) -> None:
        await controller.set_controller_state(ControllerState.CONNECTING)
        await controller.set_controller_state(ControllerState.CONNECTED)
        await asyncio.Future()

    cast("Any", controller).run_supervised = connected
    return controller


async def test_controller_runs_while_broker_is_down(
    controller: QolsysController, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    class OfflineClient:
        def __init__(self, **kwargs: Any) -> None:
            pass

        async def __aenter__(self) -> None:
            raise aiomqtt.MqttError("broker offline")

        async def __aexit__(self, *args: object) -> None:
            pass

    async def not_started(self: MqttBridgeClient) -> None:
        await asyncio.sleep(0.05)
        raise TimeoutError

    monkeypatch.setattr(aiomqtt, "Client", OfflineClient)
    monkeypatch.setattr(MqttBridgeClient, "wait_for_client_start", not_started)

    task = asyncio.create_task(controller.run_forever())
    async with asyncio.timeout(10):
        while "not reachable, retrying in background" not in caplog.text and not task.done():
            await asyncio.sleep(0.01)
    await asyncio.sleep(0.05)  # Startup continues after the warning

    assert not task.done()
    assert controller.controller_state == ControllerState.CONNECTED
    assert "not reachable, retrying in background" in caplog.text

    async with asyncio.timeout(10):
        await controller.stop()
        await task


async def test_internal_broker_failure_still_stops_controller(
    controller: QolsysController, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def fail(self: MqttBridgeBroker, startup_event: asyncio.Event, startup_result: dict[str, Any]) -> None:
        startup_event.set()
        raise OSError("address already in use")

    controller.settings.mqtt_bridge_broker_enabled = True
    monkeypatch.setattr(MqttBridgeBroker, "run_bridge_broker", fail)

    async with asyncio.timeout(10):
        with pytest.raises((OSError, RuntimeError)):
            await controller.run_forever()
