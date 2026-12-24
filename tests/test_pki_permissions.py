"""Private keys and user codes must only be accessible by their owner."""

from __future__ import annotations

import asyncio
import logging
import os
import stat
from pathlib import Path

import pytest

from qolsys_controller.controller import QolsysController
from qolsys_controller.mqtt_bridge.bridge import MqttBridge
from qolsys_controller.mqtt_bridge.broker import MqttBridgeBroker

pytestmark = pytest.mark.skipif(os.name == "nt", reason="POSIX permissions only")

MAC = "f2:16:3e:00:00:01"


def mode(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


@pytest.fixture
def controller(tmp_path: Path) -> QolsysController:
    controller = QolsysController()
    controller.settings.config_directory = str(tmp_path)
    controller.settings.check_config_directory()
    return controller


def add_file(path: Path, permissions: int) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"[]")
    path.chmod(permissions)
    return path


async def test_new_keys_are_owner_only(controller: QolsysController) -> None:
    old_umask = os.umask(0)
    try:
        assert await controller.pki.create(MAC, key_size=2048)
        assert await controller.pki.create_mqtt_bridge_certificates()
    finally:
        os.umask(old_umask)

    assert mode(controller.pki.key_file_path) == 0o600
    assert mode(controller.pki.mqtt_bridge_key_file_path) == 0o600


async def test_startup_fixes_current_files_only(controller: QolsysController, caplog: pytest.LogCaptureFixture) -> None:
    settings = controller.settings
    settings.auto_discover_pki = False
    settings.random_mac = MAC
    settings.panel_ip = "10.0.0.2"
    settings.plugin_ip = "10.0.0.3"

    pki_folder = settings.pki_directory / "f2163e000001"
    panel_key = add_file(pki_folder / "f2163e000001.key", 0o644)
    certificates = [add_file(pki_folder / f"f2163e000001.{ext}", 0o644) for ext in ("cer", "secure", "qolsys")]
    other_key = add_file(settings.pki_directory / "f2163e000002" / "f2163e000002.key", 0o644)
    users_file = add_file(settings.users_file_path, 0o755)

    with caplog.at_level(logging.DEBUG):
        await controller.config_task(start_pairing=False)

    for label, file in (("Found KEY", panel_key), ("Loading data from users.conf file", users_file)):
        assert mode(file) == 0o600
        assert f"{label} (permission changed to 0600)" in caplog.text
    assert [mode(file) for file in (*certificates, other_key)] == [0o644] * 4


async def test_broker_start_fixes_bridge_key(
    controller: QolsysController, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    controller.settings.mqtt_bridge_tls_enabled = False
    bridge_key = add_file(controller.pki.mqtt_bridge_key_file_path, 0o644)
    monkeypatch.setattr(MqttBridgeBroker, "_create_broker", lambda self: None)
    broker = MqttBridgeBroker(MqttBridge(controller))

    with caplog.at_level(logging.DEBUG):
        await broker.run_bridge_broker(asyncio.Event(), {})

    assert mode(bridge_key) == 0o600
    messages = [record.getMessage() for record in caplog.records]
    start = messages.index("MQTT Bridge Broker - Starting")
    assert messages[start + 1] == "mqtt_bridge.key (permission changed to 0600)"


@pytest.mark.parametrize(
    ("permissions", "status"),
    [
        (0o600, "permission 0600"),
        (0o644, "permission changed to 0600"),
        (0o700, "permission changed to 0600"),
        (0o400, "permission changed to 0600"),
    ],
)
def test_secure_file_sets_0600(controller: QolsysController, permissions: int, status: str) -> None:
    key = add_file(controller.pki.mqtt_bridge_key_file_path, permissions)

    assert controller.pki.secure_file(key) == status
    assert mode(key) == 0o600


def test_missing_files_are_ignored(controller: QolsysController, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING):
        controller.panel.read_users_file()
        controller.pki.secure_mqtt_bridge_key()

    assert caplog.text == ""


def test_chmod_failure_only_warns(
    controller: QolsysController, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    add_file(controller.pki.mqtt_bridge_key_file_path, 0o644)

    def denied(self: Path, mode: int) -> None:
        raise PermissionError("not owner")

    monkeypatch.setattr(Path, "chmod", denied)

    with caplog.at_level(logging.WARNING):
        controller.pki.secure_mqtt_bridge_key()

    assert "unable to change permission to 0600" in caplog.text
