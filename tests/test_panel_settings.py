"""Each panel setting property must return its own database value."""

from __future__ import annotations

import pytest

from qolsys_controller.controller import QolsysController


@pytest.mark.parametrize("name", sorted(set(QolsysController().panel.settings_panel)))
def test_setting_property_reads_its_own_value(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    panel = QolsysController().panel
    monkeypatch.setattr(panel.db, "get_setting_panel", lambda setting: setting)

    assert getattr(panel, name) == name
