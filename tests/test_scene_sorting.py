"""Scenes must be sorted by number, not as text."""

from __future__ import annotations

from qolsys_controller.controller import QolsysController
from qolsys_controller.scene import QolsysScene


def test_scenes_are_sorted_by_number() -> None:
    state = QolsysController().state
    for scene_id in ("10", "2", "1", "3"):
        state.scene_add(QolsysScene({"_id": scene_id, "scene_id": scene_id, "name": "Scene"}))

    assert [scene.scene_id for scene in state.scenes] == ["1", "2", "3", "10"]
