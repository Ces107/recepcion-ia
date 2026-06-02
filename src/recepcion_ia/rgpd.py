"""Cumplimiento RGPD básico para el recepcionista.

Dos obligaciones que sí o sí hay que cubrir en una recepcionista automática en
España:

1. **Aviso en el segundo 0**: el llamante tiene que saber que habla con un
   sistema automático y que se va a tomar nota de sus datos para que el negocio
   le devuelva la llamada (base jurídica: ejecución de medidas precontractuales
   a petición del interesado, art. 6.1.b RGPD).
2. **Minimización**: solo se captan nombre, teléfono y motivo. Nada más.

Este módulo no es asesoría legal; es el mínimo defendible para una demo y un
piloto. El texto definitivo lo valida el cliente con su asesor.
"""

from __future__ import annotations

# Aviso que se reproduce/lee al inicio de cada llamada (segundo 0).
DISCLAIMER_SECOND_ZERO = (
    "Le atiende un asistente automático. Tomaré nota de su consulta y sus datos "
    "de contacto para que le devuelvan la llamada. Si lo prefiere, dígame "
    "«quiero hablar con una persona» en cualquier momento."
)

# Datos que el sistema está autorizado a captar. Cualquier otro dato se ignora.
ALLOWED_FIELDS: tuple[str, ...] = ("name", "phone", "reason")


def retention_notice(days: int = 30) -> str:
    """Frase de retención para incluir en el registro y en el aviso de privacidad."""
    return (
        f"Los datos del aviso se conservan un máximo de {days} días para gestionar "
        "su solicitud y después se eliminan, salvo que se formalice una cita."
    )
