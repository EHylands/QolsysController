"""The bridge must be able to verify the certificate of an external broker."""

from __future__ import annotations

import asyncio
import contextlib
import ssl
from collections.abc import AsyncIterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from qolsys_controller.controller import QolsysController
from qolsys_controller.errors import QolsysConfigError
from qolsys_controller.mqtt_bridge.bridge import MqttBridge
from qolsys_controller.mqtt_bridge.client import MqttBridgeClient

MQTT_CONNECT = 0x10


def create_certificate(directory: Path, hostname: str) -> tuple[Path, Path]:
    """Create a self-signed certificate, as many home brokers use."""
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, hostname)])
    now = datetime.now(timezone.utc)  # noqa: UP017
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=1))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(hostname)]), critical=False)
        .sign(key, hashes.SHA256())
    )
    cert_file, key_file = directory / f"{hostname}.cer", directory / f"{hostname}.key"
    cert_file.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    key_file.write_bytes(
        key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    )
    return cert_file, key_file


@contextlib.asynccontextmanager
async def broker(cert_file: Path, key_file: Path) -> AsyncIterator[tuple[int, asyncio.Event]]:
    """A TLS server that records whether the client sent its MQTT CONNECT, which holds the password."""
    connect_received = asyncio.Event()

    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        with contextlib.suppress(OSError):
            if (await reader.read(1))[:1] == bytes([MQTT_CONNECT]):
                connect_received.set()
        writer.close()

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert_file, key_file)
    server = await asyncio.start_server(handle, "127.0.0.1", 0, ssl=context)
    try:
        yield server.sockets[0].getsockname()[1], connect_received
    finally:
        server.close()


@pytest.fixture
def controller() -> QolsysController:
    controller = QolsysController()
    controller.settings.mqtt_bridge_hostname = "localhost"
    controller.settings.mqtt_bridge_client_username = "user"
    controller.settings.mqtt_bridge_client_password = "secret"
    controller.settings.mqtt_bridge_tls_enabled = True
    return controller


@pytest.mark.parametrize(
    ("verify", "cert_name", "ca_name", "internal_broker", "accepted"),
    [
        (False, "localhost", None, False, True),
        (True, "localhost", "localhost", False, True),
        (True, "localhost", None, False, False),  # not signed by a system CA
        (True, "localhost", "other", False, False),  # signed by another CA
        (True, "other", "other", False, False),  # certificate of another host
        (True, "localhost", None, True, True),  # internal broker: self-signed
    ],
)
async def test_broker_certificate(
    controller: QolsysController,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    verify: bool,
    cert_name: str,
    ca_name: str | None,
    internal_broker: bool,
    accepted: bool,
) -> None:
    certificates = {name: create_certificate(tmp_path, name) for name in ("localhost", "other")}
    controller.settings.mqtt_bridge_tls_verify = verify
    controller.settings.mqtt_bridge_broker_enabled = internal_broker
    if ca_name is not None:
        controller.settings.mqtt_bridge_tls_ca_file = str(certificates[ca_name][0])

    async with broker(*certificates[cert_name]) as (port, connect_received):
        controller.settings.mqtt_bridge_port = port
        task = asyncio.create_task(MqttBridgeClient(MqttBridge(controller)).run_bridge_client())
        try:
            async with asyncio.timeout(5):
                while not connect_received.is_set() and "Connection error" not in caplog.text:
                    await asyncio.sleep(0.01)
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    assert connect_received.is_set() is accepted
    assert ("CERTIFICATE_VERIFY_FAILED" in caplog.text) is not accepted


async def test_missing_ca_file_is_a_configuration_error(controller: QolsysController, tmp_path: Path) -> None:
    controller.settings.mqtt_bridge_tls_verify = True
    controller.settings.mqtt_bridge_tls_ca_file = str(tmp_path / "missing.pem")

    with pytest.raises(ExceptionGroup) as raised:
        await MqttBridgeClient(MqttBridge(controller)).run_bridge_client()

    (error,) = raised.value.exceptions
    assert isinstance(error, QolsysConfigError)
    assert "missing.pem" in str(error)
