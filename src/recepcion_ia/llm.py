"""Modo "live": da naturalidad a las respuestas con la API de Anthropic.

Es estrictamente opcional. Si no hay ``ANTHROPIC_API_KEY`` o el paquete
``anthropic`` no está instalado, ``build_live_stylist`` devuelve ``None`` y el
agente usa las plantillas tal cual (modo scripted).

El estilista SOLO reescribe el tono del texto que ya decidió la máquina de
estados. No cambia datos, no añade información y no altera el flujo: si la
llamada falla, se devuelve el texto base. Así el cumplimiento nunca depende del
modelo.
"""

from __future__ import annotations

import os

from recepcion_ia.agent import ConversationState, ReplyStylist
from recepcion_ia.config import VerticalConfig

_MODEL = "claude-haiku-4-5-20251001"

_SYSTEM = (
    "Eres la recepcionista telefónica de {business}. Te doy una frase que ya está "
    "decidida. Reescríbela en castellano de España para que suene natural, cercana "
    "y breve, manteniendo EXACTAMENTE la misma información: no añadas datos, no "
    "inventes nombres, teléfonos ni horarios, no hagas preguntas nuevas. Devuelve "
    "solo la frase, sin comillas."
)


def build_live_stylist(config: VerticalConfig) -> ReplyStylist | None:
    """Devuelve un estilista que usa el LLM, o ``None`` si no es posible."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic
    except ImportError:
        return None

    client = anthropic.Anthropic(api_key=api_key)
    system = _SYSTEM.format(business=config.business_name)

    def stylist(base_text: str, *, intent: str, state: ConversationState) -> str:
        try:
            message = client.messages.create(
                model=_MODEL,
                max_tokens=200,
                system=system,
                messages=[{"role": "user", "content": base_text}],
            )
            for block in message.content:
                if block.type == "text":
                    text = str(block.text).strip()
                    if text:
                        return text
            return base_text
        except Exception:
            # Cualquier fallo de red/API: caemos al texto base. Nunca rompemos la llamada.
            return base_text

    return stylist
