"""The CLI must read the documented config.json keys."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from qolsys_controller.cli import load_config


@pytest.mark.parametrize(
    ("config", "expected"), [({}, True), ({"pairing_resume": True}, True), ({"pairing_resume": False}, False)]
)
def test_pairing_resume(tmp_path: Path, config: dict[str, bool], expected: bool) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"panel_ip": "10.0.0.2", **config}))

    assert load_config(str(path)).pairing_resume is expected


def test_bridge_tls_verification(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"panel_ip": "10.0.0.2"}))
    config = load_config(str(path))
    assert (config.mqtt_bridge_tls_verify, config.mqtt_bridge_tls_ca_file) == (False, "")

    path.write_text(json.dumps({"panel_ip": "10.0.0.2", "mqtt_bridge_tls_verify": True, "mqtt_bridge_tls_ca_file": "ca.pem"}))
    config = load_config(str(path))
    assert (config.mqtt_bridge_tls_verify, config.mqtt_bridge_tls_ca_file) == (True, "ca.pem")
