"""Configuración por vertical de negocio.

Cada vertical (clínica dental, fisioterapia, veterinario, peluquería) define el
saludo, el vocabulario de urgencias y los ejemplos de motivo. Añadir un negocio
nuevo es añadir una entrada a ``_VERTICALS``; no se toca la lógica del agente.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Vertical(str, Enum):
    """Tipo de negocio al que da servicio el recepcionista."""

    DENTAL = "dental"
    FISIO = "fisio"
    VETERINARIO = "veterinario"
    PELUQUERIA = "peluqueria"


@dataclass(frozen=True)
class VerticalConfig:
    """Parámetros que personalizan al recepcionista para un negocio concreto.

    Es inmutable a propósito: una conversación no debe poder mutar la
    configuración del negocio. ``business_name`` se sobre-escribe por cliente
    al instanciar el agente.
    """

    vertical: Vertical
    business_name: str
    greeting_role: str
    """Cómo se presenta el bot, p. ej. 'la asistente de la Clínica Dental Sonríe'."""
    reason_prompt: str
    """Pregunta para captar el motivo de la llamada."""
    reason_examples: tuple[str, ...]
    """Ejemplos de motivo típicos del vertical (orientan al modo live)."""
    urgency_keywords: tuple[str, ...]
    """Palabras que disparan derivación inmediata a persona."""
    urgency_action: str
    """Qué se le dice al llamante cuando se detecta urgencia."""

    def with_business_name(self, business_name: str) -> VerticalConfig:
        """Devuelve una copia con el nombre real del negocio del cliente."""
        return VerticalConfig(
            vertical=self.vertical,
            business_name=business_name,
            greeting_role=self.greeting_role.replace(self.business_name, business_name),
            reason_prompt=self.reason_prompt,
            reason_examples=self.reason_examples,
            urgency_keywords=self.urgency_keywords,
            urgency_action=self.urgency_action,
        )


# Palabras comunes a todos los verticales que indican que el llamante quiere
# hablar con una persona. Se evalúan además de las urgencias específicas.
HUMAN_HANDOFF_KEYWORDS: tuple[str, ...] = (
    "hablar con alguien",
    "hablar con una persona",
    "una persona",
    "con alguien",
    "operador",
    "humano",
    "recepción",
    "recepcion",
    "que me atienda alguien",
)


_VERTICALS: dict[Vertical, VerticalConfig] = {
    Vertical.DENTAL: VerticalConfig(
        vertical=Vertical.DENTAL,
        business_name="la clínica",
        greeting_role="la asistente virtual de la clínica",
        reason_prompt="¿En qué puedo ayudarle? ¿Pedir cita, una revisión o tiene alguna molestia?",
        reason_examples=(
            "pedir cita para una limpieza",
            "me duele una muela",
            "se me ha caído un empaste",
            "información de precios de un implante",
            "revisión anual",
        ),
        urgency_keywords=(
            "mucho dolor",
            "dolor fuerte",
            "no aguanto",
            "sangra",
            "sangrando",
            "se me ha roto",
            "flemón",
            "hinchado",
            "hinchazón",
            "golpe",
            "accidente",
            "urgencia",
            "urgente",
        ),
        urgency_action=(
            "Entiendo que es urgente. Le paso ahora mismo con una persona de la clínica "
            "y, si no le cogen, tomo sus datos para que le llamen de inmediato."
        ),
    ),
    Vertical.FISIO: VerticalConfig(
        vertical=Vertical.FISIO,
        business_name="el centro",
        greeting_role="la asistente virtual del centro de fisioterapia",
        reason_prompt="¿En qué puedo ayudarle? ¿Quiere pedir cita o consultar por una lesión?",
        reason_examples=(
            "pedir cita para un masaje",
            "me he hecho daño en la espalda",
            "rehabilitación de rodilla",
            "información de bonos de sesiones",
            "valoración de una lesión deportiva",
        ),
        urgency_keywords=(
            "mucho dolor",
            "dolor fuerte",
            "no me puedo mover",
            "no puedo andar",
            "me he caído",
            "caída",
            "golpe",
            "accidente",
            "urgencia",
            "urgente",
        ),
        urgency_action=(
            "Entiendo que necesita atención pronto. Tomo sus datos y le derivo con una "
            "persona del centro para darle la cita más cercana."
        ),
    ),
    Vertical.VETERINARIO: VerticalConfig(
        vertical=Vertical.VETERINARIO,
        business_name="la clínica veterinaria",
        greeting_role="la asistente virtual de la clínica veterinaria",
        reason_prompt="¿En qué puedo ayudarle? ¿Quiere pedir cita o consultar por su mascota?",
        reason_examples=(
            "pedir cita para vacunar al perro",
            "mi gato no come",
            "revisión anual",
            "información de precios de una castración",
            "consulta por una herida",
        ),
        urgency_keywords=(
            "no respira",
            "no se mueve",
            "sangra",
            "sangrando",
            "convulsiones",
            "ha comido",
            "intoxicado",
            "veneno",
            "atropello",
            "atropellado",
            "se muere",
            "muy grave",
            "urgencia",
            "urgente",
        ),
        urgency_action=(
            "Esto puede ser una urgencia veterinaria. Le paso ahora mismo con una persona "
            "y tomo sus datos por si se corta la llamada."
        ),
    ),
    Vertical.PELUQUERIA: VerticalConfig(
        vertical=Vertical.PELUQUERIA,
        business_name="la peluquería",
        greeting_role="la asistente virtual de la peluquería",
        reason_prompt="¿En qué puedo ayudarle? ¿Quiere pedir cita o información de un servicio?",
        reason_examples=(
            "pedir cita para corte y peinado",
            "información de precios de mechas",
            "cambiar una cita que ya tengo",
            "horario de hoy",
            "tratamiento de keratina",
        ),
        urgency_keywords=(),
        urgency_action=(
            "Le paso con una persona de la peluquería para ayudarle mejor."
        ),
    ),
}


def get_vertical_config(vertical: Vertical, business_name: str | None = None) -> VerticalConfig:
    """Devuelve la configuración de un vertical, opcionalmente con el nombre real.

    Lanza ``KeyError`` si el vertical no está registrado (no debería ocurrir
    porque ``Vertical`` es un Enum cerrado, pero lo dejamos explícito).
    """
    config = _VERTICALS[vertical]
    if business_name is not None:
        return config.with_business_name(business_name)
    return config


def available_verticals() -> list[Vertical]:
    """Lista de verticales soportados (para poblar el selector de la demo)."""
    return list(_VERTICALS.keys())
