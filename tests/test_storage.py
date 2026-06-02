"""Tests de persistencia de llamadas salvadas."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from recepcion_ia.agent import CapturedCall, Outcome
from recepcion_ia.config import Vertical, get_vertical_config
from recepcion_ia.storage import CallStore


def _fixed_clock() -> datetime:
    return datetime(2026, 6, 2, 10, 30, 0)


def _captured() -> CapturedCall:
    return CapturedCall(
        reason="pedir cita para una limpieza",
        name="María López",
        phone="600123123",
        urgent=False,
        outcome=Outcome.MESSAGE_TAKEN,
    )


def test_record_persists_and_counts(tmp_path: Path) -> None:
    path = tmp_path / "calls.json"
    store = CallStore(path, clock=_fixed_clock)
    config = get_vertical_config(Vertical.DENTAL, "Clínica Demo")

    saved = store.record(_captured(), config)

    assert saved.id == 1
    assert saved.business_name == "Clínica Demo"
    assert "María López" in saved.whatsapp_message
    assert "600123123" in saved.whatsapp_message
    assert store.count() == 1
    assert path.exists()


def test_reload_from_disk(tmp_path: Path) -> None:
    path = tmp_path / "calls.json"
    config = get_vertical_config(Vertical.DENTAL, "Clínica Demo")
    CallStore(path, clock=_fixed_clock).record(_captured(), config)

    reloaded = CallStore(path, clock=_fixed_clock)
    assert reloaded.count() == 1
    assert reloaded.all()[0].name == "María López"


def test_all_returns_most_recent_first(tmp_path: Path) -> None:
    path = tmp_path / "calls.json"
    config = get_vertical_config(Vertical.DENTAL, "Clínica Demo")
    store = CallStore(path, clock=_fixed_clock)
    store.record(_captured(), config)
    second = CapturedCall(
        reason="urgencia", name="Pedro", phone="611000000", urgent=True, outcome=Outcome.HANDOFF
    )
    store.record(second, config)

    calls = store.all()
    assert calls[0].name == "Pedro"
    assert calls[0].urgent is True
    assert "URGENTE" in calls[0].whatsapp_message
