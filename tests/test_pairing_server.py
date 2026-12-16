"""Tests for QolsysPairingServer logging of partially received pairing data."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from qolsys_controller.pairing_server import QolsysPairingServer

CERTIFICATE = b"-----BEGIN CERTIFICATE-----\nMIIB\n-----END CERTIFICATE-----\n"


@pytest.fixture
def debug_log(caplog: pytest.LogCaptureFixture) -> pytest.LogCaptureFixture:
    caplog.set_level(logging.DEBUG, logger="qolsys_controller.pairing_server")
    return caplog


def _make_reader(data: bytes, *, eof: bool = True, limit: int = 2**16) -> asyncio.StreamReader:
    reader = asyncio.StreamReader(limit=limit)
    reader.feed_data(data)
    if eof:
        reader.feed_eof()
    return reader


class TestReadHelpers:
    async def test_read_certificate_returns_certificate(self) -> None:
        pairing = QolsysPairingServer(MagicMock(), MagicMock())
        assert await pairing._read_certificate(_make_reader(CERTIFICATE), "Qolsys Certificate") == CERTIFICATE

    async def test_read_certificate_logs_bytes_before_certificate(self, debug_log: pytest.LogCaptureFixture) -> None:
        pairing = QolsysPairingServer(MagicMock(), MagicMock())
        result = await pairing._read_certificate(_make_reader(b"unexpected" + CERTIFICATE), "Qolsys Certificate")
        assert result == CERTIFICATE
        assert "Qolsys Certificate - received before certificate: b'unexpected'" in debug_log.text

    async def test_read_certificate_logs_partial_on_close(self, debug_log: pytest.LogCaptureFixture) -> None:
        pairing = QolsysPairingServer(MagicMock(), MagicMock())
        with pytest.raises(asyncio.IncompleteReadError):
            await pairing._read_certificate(_make_reader(b"no token here"), "Signed Client Certificate")
        assert "Signed Client Certificate - connection closed, received 13 bytes: b'no token here'" in debug_log.text

    async def test_read_certificate_logs_partial_certificate_on_close(self, debug_log: pytest.LogCaptureFixture) -> None:
        pairing = QolsysPairingServer(MagicMock(), MagicMock())
        with pytest.raises(asyncio.IncompleteReadError):
            await pairing._read_certificate(_make_reader(CERTIFICATE[:32]), "Qolsys Certificate")
        assert "Qolsys Certificate - connection closed, received 4 bytes: b'MIIB'" in debug_log.text

    async def test_read_certificate_logs_data_on_limit_overrun(self, debug_log: pytest.LogCaptureFixture) -> None:
        pairing = QolsysPairingServer(MagicMock(), MagicMock())
        with pytest.raises(asyncio.LimitOverrunError):
            await pairing._read_certificate(_make_reader(b"x" * 100, eof=False, limit=16), "Qolsys Certificate")
        assert "Qolsys Certificate - token not found in" in debug_log.text
        assert "xxxxxxxxxx" in debug_log.text

    async def test_read_exactly_logs_partial_on_close(self, debug_log: pytest.LogCaptureFixture) -> None:
        pairing = QolsysPairingServer(MagicMock(), MagicMock())
        with pytest.raises(asyncio.IncompleteReadError):
            await pairing._read_exactly(_make_reader(b"AA:BB"), 17, "Panel MAC")
        assert "Panel MAC - connection closed after 5 of 17 bytes: b'AA:BB'" in debug_log.text


class TestStop:
    async def _start(self, tmp_path: Path) -> tuple[QolsysPairingServer, int]:
        settings = MagicMock()
        settings.random_mac = "aa:bb:cc:dd:ee:ff"
        pki = MagicMock()
        pki.csr_file_path = tmp_path / "client.csr"
        pki.csr_file_path.write_bytes(b"CSR")

        pairing = QolsysPairingServer(settings, pki)
        server = await asyncio.start_server(pairing.handle_client, "127.0.0.1", 0)
        pairing._server = server
        pairing._server_task = asyncio.create_task(server.serve_forever())
        return pairing, server.sockets[0].getsockname()[1]

    async def test_stop_logs_data_from_stalled_panel(self, tmp_path: Path, debug_log: pytest.LogCaptureFixture) -> None:
        # Panel receives the CSR, sends part of the signed certificate, then stops sending (pairing timeout).
        # stop() must unblock the read, log what was received, and return; on Python 3.12 it used to hang.
        pairing, port = await self._start(tmp_path)
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write((17).to_bytes(2, "big") + b"AA:BB:CC:DD:EE:FF")
        await reader.readuntil(b"sent")

        writer.write(b"-----BEGIN CERT")
        await writer.drain()
        await asyncio.sleep(0.1)

        await asyncio.wait_for(pairing.stop(), 3)
        writer.close()

        assert "Signed Client Certificate - connection closed, received 15 bytes: b'-----BEGIN CERT'" in debug_log.text
        assert "Connection closed by stop()" in debug_log.text
        assert "Pairing failed" not in debug_log.text

    async def test_stop_without_client(self, tmp_path: Path) -> None:
        pairing, _ = await self._start(tmp_path)
        await asyncio.wait_for(pairing.stop(), 3)

    async def test_stop_aborts_active_client(self) -> None:
        # Python 3.14 closes clients when serve_forever() is cancelled, so the test above passes there
        # even without the abort; check it directly.
        pairing = QolsysPairingServer(MagicMock(), MagicMock())
        client_writer = MagicMock()
        pairing._client_writer = client_writer
        await pairing.stop()
        client_writer.transport.abort.assert_called_once_with()
