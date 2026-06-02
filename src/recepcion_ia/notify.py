"""Generación del aviso que recibe el negocio por WhatsApp/email.

A partir de los datos captados, arma el texto que se le envía al dueño para que
devuelva la llamada. Este aviso es el producto visible: cada uno es una llamada
que antes se perdía.
"""

from __future__ import annotations

from recepcion_ia.agent import CapturedCall, Outcome
from recepcion_ia.config import VerticalConfig

_OUTCOME_LABEL: dict[Outcome, str] = {
    Outcome.MESSAGE_TAKEN: "Devolver la llamada",
    Outcome.HANDOFF: "Derivado a persona",
}


def build_whatsapp_message(
    captured: CapturedCall,
    config: VerticalConfig,
    *,
    when: str,
) -> str:
    """Texto del aviso para el negocio. ``when`` es una marca de tiempo ya formateada."""
    urgency = "⚠️ URGENTE" if captured.urgent else "Normal"
    phone = captured.phone or "(no facilitado)"
    return (
        f"📞 Llamada captada por Recepción IA — {config.business_name}\n"
        f"Nombre: {captured.name}\n"
        f"Teléfono: {phone}\n"
        f"Motivo: {captured.reason}\n"
        f"Prioridad: {urgency}\n"
        f"Acción: {_OUTCOME_LABEL[captured.outcome]}\n"
        f"Hora: {when}"
    )
