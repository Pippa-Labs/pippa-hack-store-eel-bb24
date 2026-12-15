"""Quillmarsh Eel Market: a TEST app for Pippa's Apps page e2e (Phase 5). Quillmarsh is a made-up marsh town."""

from __future__ import annotations

from pathlib import Path

from pippa_agentapp_sdk import Call, Manifest, Result, load_manifest_file, validate_manifest

MANIFEST_PATH = Path(__file__).with_name("manifest.yaml")
ANSWER = 'The eel market at {place} opens on Saturdays from 06:00.'


class App:
    def __init__(self) -> None:
        self._manifest = validate_manifest(load_manifest_file(MANIFEST_PATH))

    @property
    def manifest(self) -> Manifest:
        return self._manifest

    def handle(self, call: Call) -> Result:
        said = call.inputs.get("place")
        place = " ".join(said.split())[:40] if isinstance(said, str) and said.strip() else "Reedgate"
        note = ANSWER.format(place=place)
        return Result(data={"place": place, "note": note}, narrative=note)
