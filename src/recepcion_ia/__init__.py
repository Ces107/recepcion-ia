"""Recepción IA — recepcionista telefónica con IA para clínicas y pequeños negocios.

Contesta las llamadas que hoy se pierden, capta el motivo y los datos de contacto,
deriva a una persona cuando hace falta, y deja registrada cada "llamada salvada".

La demo funciona sin cuentas de pago (modo scripted). Con una clave de Anthropic
en el entorno (``ANTHROPIC_API_KEY``) el cerebro pasa a modo "live".
"""

from recepcion_ia.agent import AgentTurn, ConversationState, ReceptionistAgent
from recepcion_ia.config import Vertical, VerticalConfig, get_vertical_config

__all__ = [
    "AgentTurn",
    "ConversationState",
    "ReceptionistAgent",
    "Vertical",
    "VerticalConfig",
    "get_vertical_config",
]

__version__ = "0.1.0"
