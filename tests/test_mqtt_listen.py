"""An unexpected panel message must be logged and skipped, not stop the controller."""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any, cast

import aiomqtt
import pytest

from qolsys_controller.controller import QolsysController

MAC = "f2:16:3e:00:00:01"
RESPONSE_TOPIC = f"response_{MAC}"


@pytest.fixture
def controller() -> QolsysController:
    controller = QolsysController()
    controller.settings.random_mac = MAC
    return controller


async def listen(controller: QolsysController, *messages: tuple[str, bytes]) -> None:
    async def stream() -> AsyncIterator[SimpleNamespace]:
        for topic, payload in messages:
            yield SimpleNamespace(topic=aiomqtt.Topic(topic), payload=payload)

    await controller.mqtt_listen_task(cast("Any", SimpleNamespace(messages=stream())))


def db_changed(uri: str, **fields: Any) -> bytes:
    return json.dumps({"eventName": "dbChanged", "dbOperation": "update", "uri": uri, **fields}).encode()


async def test_unexpected_messages_are_skipped(controller: QolsysController, caplog: pytest.LogCaptureFixture) -> None:
    db = controller.panel.db
    bad_messages = [
        ("iq2meid", db_changed(db.table_sensor.uri, contentValues="x")),  # contentValues is not a dict
        # invalid SQL on a table that raises
        ("iq2meid", db_changed(db.table_state.uri, contentValues={"value": "x"}, selection="name=")),
        ("iq2meid", b"[]"),
        ("ZWAVE_RESPONSE", b"{}"),
        (RESPONSE_TOPIC, b"[]"),
    ]
    waiter: asyncio.Future[Any] = asyncio.get_running_loop().create_future()
    controller.mqtt_command_queue.waiters["abc"] = waiter

    with caplog.at_level(logging.ERROR):
        await listen(controller, *bad_messages, (RESPONSE_TOPIC, b'{"requestID": "abc"}'))

    # The valid message after the bad ones is still handled.
    assert waiter.result() == {"requestID": "abc"}
    skipped = [r for r in caplog.records if "Ignoring unexpected message" in r.getMessage()]
    assert len(skipped) == len(bad_messages)
    assert all(r.exc_info for r in skipped)


async def test_payload_is_not_logged(controller: QolsysController, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.DEBUG):
        await listen(controller, ("iq2meid", b'["secret-user-code"]'))

    assert "Ignoring unexpected message on topic iq2meid" in caplog.text
    assert "secret-user-code" not in caplog.text


async def test_cancellation_still_stops_listener(controller: QolsysController, monkeypatch: pytest.MonkeyPatch) -> None:
    async def cancelled(response: dict[str, str]) -> None:
        raise asyncio.CancelledError

    monkeypatch.setattr(controller.mqtt_command_queue, "handle_response", cancelled)

    with pytest.raises(asyncio.CancelledError):
        await listen(controller, (RESPONSE_TOPIC, b"{}"))
