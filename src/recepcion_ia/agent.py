"""Motor conversacional del recepcionista.

Es una máquina de estados determinista: capta motivo, nombre y teléfono, deriva a
una persona ante una urgencia o si el llamante lo pide, y termina produciendo una
``CapturedCall``. El texto de cada turno sale de plantillas; el modo "live" (LLM)
solo reescribe ese texto para que suene natural, nunca decide las transiciones.
Así el cumplimiento (aviso RGPD, derivación, datos mínimos) no depende del modelo.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from recepcion_ia.config import HUMAN_HANDOFF_KEYWORDS, VerticalConfig
from recepcion_ia.rgpd import DISCLAIMER_SECOND_ZERO


class Phase(str, Enum):
    """Fase de la conversación."""

    GREETING = "greeting"
    ASK_REASON = "ask_reason"
    ASK_NAME = "ask_name"
    ASK_PHONE = "ask_phone"
    CONFIRM = "confirm"
    DONE = "done"
    HANDOFF = "handoff"


class Outcome(str, Enum):
    """Cómo terminó la llamada."""

    MESSAGE_TAKEN = "message_taken"
    """Se tomó el aviso para devolver la llamada / agendar."""
    HANDOFF = "handoff"
    """Se derivó a una persona (urgencia o petición del llamante)."""


_URGENCY_NEGATIONS = (
    "no es urgente",
    "no urgente",
    "nada urgente",
    "sin urgencia",
    "no corre prisa",
)
_AFFIRMATIVE = ("si", "sí", "correcto", "vale", "ok", "okay", "eso es", "exacto", "perfecto")
_NEGATIVE = ("no", "incorrecto", "mal", "error", "está mal", "esta mal")
# Móvil o fijo español (9 dígitos, empieza por 6/7/8/9), con separadores libres
# entre dígitos para admitir 600123123, 600 123 123 y 600 12 31 23.
_SPANISH_PHONE = re.compile(r"(?:\+?34[\s.-]?)?([6789](?:[\s.-]?\d){8})")


def _normalize(text: str) -> str:
    """Minúsculas sin tildes, para comparar contra palabras clave de forma robusta."""
    lowered = text.casefold().strip()
    decomposed = unicodedata.normalize("NFD", lowered)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def _contains_any(haystack_normalized: str, needles: tuple[str, ...]) -> bool:
    return any(_normalize(n) in haystack_normalized for n in needles)


def extract_phone(text: str) -> str | None:
    """Extrae un teléfono español válido (móvil o fijo, 9 dígitos) o ``None``."""
    match = _SPANISH_PHONE.search(text)
    if match is None:
        return None
    digits = re.sub(r"\D", "", match.group(1))
    return digits if len(digits) == 9 else None


def extract_name(text: str) -> str:
    """Extrae el nombre de frases como «me llamo X» / «soy X» o usa el texto corto.

    Se queda con un nombre plausible (hasta 4 palabras) y lo capitaliza. No es
    perfecto, pero un nombre mal captado se corrige en la fase de confirmación.
    """
    stripped = text.strip().rstrip(".")
    lowered = _normalize(stripped)
    for lead in ("me llamo ", "mi nombre es ", "soy ", "le llama "):
        idx = lowered.find(lead)
        if idx != -1:
            stripped = stripped[idx + len(lead) :].strip()
            break
    words = stripped.split()
    candidate = " ".join(words[:4]) if words else stripped
    return candidate.title()


@dataclass(frozen=True)
class CapturedCall:
    """Datos mínimos captados en la llamada (sin tiempo ni formato de aviso)."""

    reason: str
    name: str
    phone: str | None
    urgent: bool
    outcome: Outcome


@dataclass
class ConversationState:
    """Estado mutable de una conversación en curso."""

    phase: Phase = Phase.GREETING
    reason: str = ""
    name: str = ""
    phone: str | None = None
    urgent: bool = False
    handoff_pending: bool = False

    def is_finished(self) -> bool:
        return self.phase in (Phase.DONE, Phase.HANDOFF)


@dataclass(frozen=True)
class AgentTurn:
    """Resultado de un turno: lo que dice el bot y, si terminó, los datos captados."""

    reply: str
    state: ConversationState
    finished: bool
    captured: CapturedCall | None = None


# Función que da naturalidad al texto en modo "live". Recibe el texto base y un
# rótulo de intención; devuelve el texto (posiblemente reescrito). El modo
# scripted usa la identidad (devuelve el texto tal cual).
class ReplyStylist(Protocol):
    def __call__(self, base_text: str, *, intent: str, state: ConversationState) -> str: ...


def _identity_stylist(base_text: str, *, intent: str, state: ConversationState) -> str:
    return base_text


class ReceptionistAgent:
    """Recepcionista para un negocio concreto.

    Uso::

        agent = ReceptionistAgent(config)
        turn = agent.start()              # saludo + aviso RGPD
        turn = agent.respond("me duele una muela")
        ...

    El agente es de un solo uso por llamada: mantiene su propio
    ``ConversationState``. Para una llamada nueva, instánciese otro agente.
    """

    def __init__(
        self,
        config: VerticalConfig,
        *,
        stylist: ReplyStylist | None = None,
    ) -> None:
        self._config = config
        self._state = ConversationState()
        self._stylist: ReplyStylist = stylist or _identity_stylist

    @property
    def state(self) -> ConversationState:
        return self._state

    @property
    def config(self) -> VerticalConfig:
        return self._config

    def start(self) -> AgentTurn:
        """Primer turno: aviso RGPD (segundo 0) + saludo + pregunta por el motivo."""
        self._state.phase = Phase.ASK_REASON
        base = (
            f"{DISCLAIMER_SECOND_ZERO} Hola, soy {self._config.greeting_role}. "
            f"{self._config.reason_prompt}"
        )
        return self._turn(base, intent="greeting")

    def respond(self, user_text: str) -> AgentTurn:
        """Procesa una intervención del llamante y avanza la conversación."""
        if self._state.is_finished():
            return self._turn(
                "Gracias por su llamada. Hasta pronto.",
                intent="closed",
            )

        normalized = _normalize(user_text)

        # La derivación a persona tiene prioridad sobre el flujo normal, en
        # cualquier fase: urgencia del vertical o petición explícita del llamante.
        if self._detects_urgency(normalized) or self._detects_human_request(normalized):
            return self._begin_handoff(user_text)

        handler = {
            Phase.ASK_REASON: self._handle_reason,
            Phase.ASK_NAME: self._handle_name,
            Phase.ASK_PHONE: self._handle_phone,
            Phase.CONFIRM: self._handle_confirm,
        }[self._state.phase]
        return handler(user_text)

    # -- detección -------------------------------------------------------

    def _detects_urgency(self, normalized: str) -> bool:
        # Si el llamante niega la urgencia («no es urgente»), no derivamos solo por
        # la palabra «urgente»: exigimos una señal clínica fuerte (sangra, no
        # respira, mucho dolor...). Derivar de más es preferible a derivar de
        # menos, pero un «no es urgente» suelto no debería disparar el handoff.
        if _contains_any(normalized, _URGENCY_NEGATIONS):
            hard_signals = tuple(
                kw for kw in self._config.urgency_keywords if kw not in ("urgente", "urgencia")
            )
            return _contains_any(normalized, hard_signals)
        return _contains_any(normalized, self._config.urgency_keywords)

    def _detects_human_request(self, normalized: str) -> bool:
        return _contains_any(normalized, HUMAN_HANDOFF_KEYWORDS)

    # -- handlers de fase ------------------------------------------------

    def _handle_reason(self, user_text: str) -> AgentTurn:
        self._state.reason = user_text.strip()
        self._state.phase = Phase.ASK_NAME
        return self._turn("Muy bien. ¿Me dice su nombre, por favor?", intent="ask_name")

    def _handle_name(self, user_text: str) -> AgentTurn:
        self._state.name = extract_name(user_text)
        self._state.phase = Phase.ASK_PHONE
        base = (
            f"Gracias, {self._state.name}. ¿A qué teléfono le pueden devolver la llamada?"
        )
        return self._turn(base, intent="ask_phone")

    def _handle_phone(self, user_text: str) -> AgentTurn:
        phone = extract_phone(user_text)
        if phone is None:
            return self._turn(
                "No he cogido bien el número. ¿Me lo repite? Son nueve cifras.",
                intent="ask_phone_retry",
            )
        self._state.phone = phone
        if self._state.handoff_pending:
            return self._finish_handoff()
        self._state.phase = Phase.CONFIRM
        base = (
            f"Perfecto. Confirmo: {self._state.name}, teléfono {phone}, "
            f"motivo «{self._state.reason}». ¿Es correcto?"
        )
        return self._turn(base, intent="confirm")

    def _handle_confirm(self, user_text: str) -> AgentTurn:
        normalized = _normalize(user_text)
        if _contains_any(normalized, _NEGATIVE) and not _contains_any(normalized, _AFFIRMATIVE):
            self._state.phase = Phase.ASK_NAME
            return self._turn(
                "Disculpe. Vamos a corregirlo. ¿Me repite su nombre?",
                intent="confirm_retry",
            )
        return self._finish_message_taken()

    # -- cierres ---------------------------------------------------------

    def _begin_handoff(self, user_text: str) -> AgentTurn:
        normalized = _normalize(user_text)
        self._state.urgent = self._detects_urgency(normalized)
        # Si aún no hay teléfono, lo pedimos una vez antes de derivar, por si se
        # corta la llamada (lo pide el guion de venta: derivar Y tomar datos).
        if self._state.phone is None:
            self._state.handoff_pending = True
            self._state.phase = Phase.ASK_PHONE
            base = (
                f"{self._config.urgency_action} "
                "¿Me deja un teléfono por si se corta la llamada?"
            )
            return self._turn(base, intent="handoff_ask_phone")
        return self._finish_handoff()

    def _finish_handoff(self) -> AgentTurn:
        self._state.phase = Phase.HANDOFF
        captured = CapturedCall(
            reason=self._state.reason or "(no indicado)",
            name=self._state.name or "(no indicado)",
            phone=self._state.phone,
            urgent=self._state.urgent,
            outcome=Outcome.HANDOFF,
        )
        base = (
            f"{self._config.urgency_action} "
            "Ya he avisado para que le atiendan enseguida. Gracias."
            if self._state.urgent
            else "Le paso con una persona y dejo aviso con sus datos. Gracias."
        )
        return self._turn(base, intent="handoff_done", captured=captured)

    def _finish_message_taken(self) -> AgentTurn:
        self._state.phase = Phase.DONE
        captured = CapturedCall(
            reason=self._state.reason or "(no indicado)",
            name=self._state.name or "(no indicado)",
            phone=self._state.phone,
            urgent=self._state.urgent,
            outcome=Outcome.MESSAGE_TAKEN,
        )
        base = (
            f"Estupendo. Le devolverán la llamada lo antes posible al {self._state.phone}. "
            "Que tenga un buen día."
        )
        return self._turn(base, intent="message_taken_done", captured=captured)

    # -- util ------------------------------------------------------------

    def _turn(
        self,
        base_text: str,
        *,
        intent: str,
        captured: CapturedCall | None = None,
    ) -> AgentTurn:
        styled = self._stylist(base_text, intent=intent, state=self._state)
        return AgentTurn(
            reply=styled,
            state=self._state,
            finished=self._state.is_finished(),
            captured=captured,
        )
