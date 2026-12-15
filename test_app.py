"""Tests for this test app (Pippa's Apps page e2e, Phase 5). Publishing runs them."""

from __future__ import annotations

from app import App

APP_ID = "hack.store_eel_bb24"
OUTCOMES = ['eel.market']


def test_the_manifest_is_valid():
    app = App()
    assert app.manifest.app_id == APP_ID
    assert [o.id for o in app.manifest.outcomes] == OUTCOMES
