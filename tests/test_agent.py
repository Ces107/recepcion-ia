"""Tests del motor conversacional."""

from __future__ import annotations

from recepcion_ia.agent import (
    Outcome,
    Phase,
    ReceptionistAgent,
    extract_name,
    extract_phone,
)
from recepcion_ia.config import Vertical, get_vertical_config


def _agent(vertical: Vertical = Vertical.DENTAL) -> ReceptionistAgent:
    return ReceptionistAgent(get_vertical_config(vertical, "Negocio Demo"))


def test_full_flow_captures_message() -> None:
    agent = _agent()
    start = agent.start()
    assert "asistente automático" in start.reply.lower()
    assert agent.state.phase is Phase.ASK_REASON

    agent.respond("quiero pedir cita para una limpieza")
    agent.respond("me llamo María López")
    agent.respond("mi teléfono es 600123123")
    final = agent.respond("sí, correcto")

    assert final.finished
    assert final.captured is not None
    assert final.captured.outcome is Outcome.MESSAGE_TAKEN
    assert final.captured.name == "María López"
    assert final.captured.phone == "600123123"
    assert final.captured.urgent is False
    assert "limpieza" in final.captured.reason


def test_urgency_triggers_handoff_and_still_takes_phone() -> None:
    agent = _agent(Vertical.VETERINARIO)
    agent.start()
    turn = agent.respond("mi perro no respira, es urgente")
    assert not turn.finished  # primero pide teléfono
    final = agent.respond("666555444")
    assert final.finished
    assert final.captured is not None
    assert final.captured.outcome is Outcome.HANDOFF
    assert final.captured.urgent is True
    assert final.captured.phone == "666555444"


def test_negated_urgency_does_not_handoff() -> None:
    # "no es urgente" no debe disparar la derivación por urgencia (TD-001).
    agent = _agent(Vertical.DENTAL)
    agent.start()
    turn = agent.respond("no es urgente, solo quería pedir cita")
    assert agent.state.phase is Phase.ASK_NAME  # siguió el flujo normal
    assert not turn.finished


def test_negated_urgency_with_hard_signal_still_handoffs() -> None:
    # Pero si hay una señal clínica fuerte, deriva aunque diga "no es urgente".
    agent = _agent(Vertical.VETERINARIO)
    agent.start()
    turn = agent.respond("no es urgente pero mi perro no respira bien")
    assert agent.state.phase is Phase.ASK_PHONE
    assert agent.state.urgent is True
    assert not turn.finished


def test_human_request_handoff() -> None:
    agent = _agent(Vertical.PELUQUERIA)
    agent.start()
    agent.respond("quiero hablar con una persona")
    final = agent.respond("611222333")
    assert final.captured is not None
    assert final.captured.outcome is Outcome.HANDOFF
    assert final.captured.urgent is False


def test_handoff_when_phone_already_known_finishes_immediately() -> None:
    agent = _agent()
    agent.start()
    agent.respond("pedir cita")
    agent.respond("Juan")
    agent.respond("600111222")  # -> CONFIRM, ya tenemos teléfono
    final = agent.respond("quiero hablar con una persona")
    assert final.finished
    assert final.captured is not None
    assert final.captured.outcome is Outcome.HANDOFF
    assert final.captured.phone == "600111222"


def test_invalid_phone_is_retried() -> None:
    agent = _agent()
    agent.start()
    agent.respond("pedir cita")
    agent.respond("Ana")
    turn = agent.respond("no me lo sé")
    assert not turn.finished
    assert "repite" in turn.reply.lower()
    assert agent.state.phase is Phase.ASK_PHONE


def test_confirm_negative_reopens_name() -> None:
    agent = _agent()
    agent.start()
    agent.respond("pedir cita")
    agent.respond("nombre mal")
    agent.respond("600123123")
    turn = agent.respond("no, está mal")
    assert not turn.finished
    assert agent.state.phase is Phase.ASK_NAME


def test_responding_after_finished_is_safe() -> None:
    agent = _agent()
    agent.start()
    agent.respond("pedir cita")
    agent.respond("Ana")
    agent.respond("600123123")
    agent.respond("sí")
    after = agent.respond("hola?")
    assert after.finished
    assert after.captured is None  # no se vuelve a capturar


def test_extract_phone_variants() -> None:
    assert extract_phone("600123123") == "600123123"
    assert extract_phone("mi número es 600 12 31 23") == "600123123"
    assert extract_phone("+34 600-123-123") == "600123123"
    assert extract_phone("llámame al 961234567") == "961234567"
    assert extract_phone("no tengo número") is None
    assert extract_phone("12345") is None


def test_extract_name_variants() -> None:
    assert extract_name("me llamo María López") == "María López"
    assert extract_name("soy Juan") == "Juan"
    assert extract_name("Pedro") == "Pedro"
    assert extract_name("mi nombre es ana garcía") == "Ana García"


def test_stylist_is_applied() -> None:
    def shout(base_text: str, *, intent: str, state: object) -> str:
        return base_text.upper()

    agent = ReceptionistAgent(
        get_vertical_config(Vertical.DENTAL, "X"), stylist=shout
    )
    turn = agent.start()
    assert turn.reply == turn.reply.upper()
