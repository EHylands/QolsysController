"""The bridge client must retry quickly again after a successful connection."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import aiomqtt
import pytest

from qolsys_controller.mqtt_bridge.client import MqttBridgeClient


async def test_reconnect_delay_resets_after_connection(monkeypatch: pytest.MonkeyPatch) -> None:
    connections = iter([False, False, True, False])
    delays: list[float] = []

    class FakeClient:
        def __init__(self, **kwargs: Any) -> None:
            self.subscribe = AsyncMock()
            self.publish = AsyncMock()

        async def __aenter__(self) -> FakeClient:
            if not next(connections):
                raise aiomqtt.MqttError("broker offline")
            return self

        async def __aexit__(self, *args: object) -> None:
            pass

        @property
        def messages(self) -> AsyncIterator[Any]:
            async def disconnect() -> AsyncIterator[Any]:
                raise aiomqtt.MqttError("disconnected")
                yield

            return disconnect()

    async def record_delay(delay: float) -> None:
        delays.append(delay)
        if len(delays) == 4:
            raise asyncio.CancelledError

    monkeypatch.setattr(aiomqtt, "Client", FakeClient)
    monkeypatch.setattr(asyncio, "sleep", record_delay)
    client = MqttBridgeClient(MagicMock())
    monkeypatch.setattr(client, "_register_events", lambda: None)
    monkeypatch.setattr(client, "_refresh_state", lambda: None)

    with pytest.raises(asyncio.CancelledError):
        await client.run_bridge_client()

    # Two failures, then a connection that drops, then another failure.
    assert delays == [1, 2, 1, 2]
