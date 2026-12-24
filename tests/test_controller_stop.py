"""stop() must end run_forever whatever the controller is doing."""

from __future__ import annotations

import asyncio
from typing import Any, cast

import aiomqtt
import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.enum_qolsys import ControllerState


@pytest.fixture
def controller() -> QolsysController:
    controller = QolsysController()
    controller.settings.mqtt_bridge_enabled = False
    controller._is_configured = True
    return controller


async def start(controller: QolsysController, state: ControllerState) -> asyncio.Task[None]:
    task = asyncio.create_task(controller.run_forever())
    async with asyncio.timeout(2):
        while controller.controller_state != state:
            await asyncio.sleep(0)
    return task


async def assert_stops(controller: QolsysController, task: asyncio.Task[None]) -> None:
    async with asyncio.timeout(2):
        await controller.stop()
        await task  # returns normally

    assert controller.controller_state == ControllerState.STOPPED
    assert controller._supervisor_task is not None and controller._supervisor_task.done()


def panel_offline(controller: QolsysController) -> None:
    async def fail() -> aiomqtt.Client:
        raise aiomqtt.MqttError("No route to host")

    cast("Any", controller).mqtt_open_transport_task = fail


async def test_stop_while_reconnecting(controller: QolsysController) -> None:
    panel_offline(controller)
    task = await start(controller, ControllerState.RECONNECTING)

    await assert_stops(controller, task)


async def test_stop_while_connecting(controller: QolsysController) -> None:
    async def hang() -> None:
        await asyncio.Future()

    cast("Any", controller).mqtt_open_transport_task = hang
    task = await start(controller, ControllerState.CONNECTING)

    await assert_stops(controller, task)


async def test_stop_while_connected(controller: QolsysController) -> None:
    async def connected(reconnect: bool = True, start_pairing: bool = False) -> None:
        await controller.set_controller_state(ControllerState.CONNECTING)
        await controller.set_controller_state(ControllerState.CONNECTED)
        await asyncio.Future()

    cast("Any", controller).run_supervised = connected
    task = await start(controller, ControllerState.CONNECTED)

    await assert_stops(controller, task)


async def test_controller_can_restart_after_stop(controller: QolsysController) -> None:
    panel_offline(controller)

    for _ in range(2):
        task = await start(controller, ControllerState.RECONNECTING)
        await assert_stops(controller, task)


async def test_run_once_still_returns(controller: QolsysController) -> None:
    async def connected(reconnect: bool = True, start_pairing: bool = False) -> None:
        await controller.set_controller_state(ControllerState.CONNECTING)
        await controller.set_controller_state(ControllerState.CONNECTED)
        await asyncio.Future()

    cast("Any", controller).run_supervised = connected

    async with asyncio.timeout(2):
        await controller.run_forever(run_once=True)

    assert controller.controller_state == ControllerState.STOPPED
