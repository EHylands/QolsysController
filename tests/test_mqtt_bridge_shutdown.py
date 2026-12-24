"""The internal broker must stay up until the offline status is published."""

from __future__ import annotations

import asyncio
import json
import socket
from typing import Any, cast

import aiomqtt
from passlib.hash import sha512_crypt

from qolsys_controller.controller import QolsysController
from qolsys_controller.enum_qolsys import ControllerState


async def test_offline_status_is_received_on_shutdown() -> None:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    controller = QolsysController()
    controller.settings.plugin_ip = "127.0.0.1"
    controller.settings.mqtt_bridge_enabled = True
    controller.settings.mqtt_bridge_broker_enabled = True
    controller.settings.mqtt_bridge_tls_enabled = False
    controller.settings.mqtt_bridge_port = port
    controller.settings.mqtt_bridge_broker_allowed_users = {"user": sha512_crypt.hash("password")}

    async def connected(reconnect: bool = True, start_pairing: bool = False) -> None:
        await controller.set_controller_state(ControllerState.CONNECTING)
        await controller.set_controller_state(ControllerState.CONNECTED)
        await asyncio.Future()

    cast("Any", controller).run_supervised = connected
    statuses: list[bool] = []

    async with asyncio.timeout(20):
        task = asyncio.create_task(controller.run_forever())
        while controller._mqtt_bridge is None or not controller._mqtt_bridge._ready_event.is_set():
            assert not task.done()
            await asyncio.sleep(0.01)

        try:
            async with aiomqtt.Client("127.0.0.1", port, username="user", password="password") as subscriber:
                await subscriber.subscribe(controller._mqtt_bridge.status_topic, qos=1)
                async for message in subscriber.messages:
                    statuses.append(json.loads(message.payload)["connected"])
                    if statuses == [True]:
                        stop = asyncio.create_task(controller.stop())
        except aiomqtt.MqttError:
            pass  # The broker is stopped

        await stop
        await task

    assert statuses[-1] is False
