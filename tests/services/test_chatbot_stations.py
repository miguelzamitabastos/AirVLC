"""Resolución de estaciones en texto (voz/chat)."""

from src.services.chatbot_orchestrator_v2 import (
    _normalize_station_name,
    _resolve_compare_station_pair,
    _stations_mentioned_in_text,
)


def test_puerto_valencia_in_compare_phrase():
    found = _stations_mentioned_in_text(
        "compara la estación puerto Valencia con Molí del sol"
    )
    assert "Puerto Valencia" in found
    assert "Molí del Sol" in found
    assert len(found) == 2


def test_normalize_station_alias():
    assert _normalize_station_name("puerto valencia") == "Puerto Valencia"


def test_longer_name_before_short_alias():
    """«Puerto Valencia» no debe resolverse solo como «Puerto» / Moll."""
    found = _stations_mentioned_in_text("puerto valencia y francia")
    assert found[0] == "Puerto Valencia"
    assert "Francia" in found


def test_lex_valencia_slot_overridden_by_voice_text():
    """Lex suele rellenar EstacionA=Valencia; el STT dice puerto Valencia."""
    slots = {
        "EstacionA": {"value": {"interpretedValue": "Valencia"}},
        "EstacionB": {"value": {"interpretedValue": "Molí del Sol"}},
    }
    a, b = _resolve_compare_station_pair(
        slots, user_text="compara puerto Valencia con Molí del sol"
    )
    assert a == "Puerto Valencia"
    assert b == "Molí del Sol"
