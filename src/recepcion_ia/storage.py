"""Persistencia de las "llamadas salvadas".

Cada llamada terminada se guarda en un fichero JSON (append). Es deliberadamente
simple: para una demo y un piloto no hace falta una base de datos, y un JSON
legible es fácil de enseñar al cliente. El reloj se inyecta para poder testear
de forma determinista.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from recepcion_ia.agent import CapturedCall
from recepcion_ia.config import VerticalConfig
from recepcion_ia.notify import build_whatsapp_message

Clock = Callable[[], datetime]


@dataclass(frozen=True)
class SavedCall:
    """Una llamada captada y registrada, lista para enseñar en el panel."""

    id: int
    created_at: str
    business_name: str
    vertical: str
    name: str
    phone: str | None
    reason: str
    urgent: bool
    outcome: str
    whatsapp_message: str


class CallStore:
    """Almacén de llamadas salvadas respaldado por un fichero JSON."""

    def __init__(self, path: Path, *, clock: Clock | None = None) -> None:
        self._path = path
        self._clock: Clock = clock or datetime.now
        self._calls: list[SavedCall] = self._load()

    def _load(self) -> list[SavedCall]:
        if not self._path.exists():
            return []
        raw = json.loads(self._path.read_text(encoding="utf-8"))
        return [SavedCall(**item) for item in raw]

    def _persist(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(call) for call in self._calls]
        self._path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def record(self, captured: CapturedCall, config: VerticalConfig) -> SavedCall:
        """Registra una llamada captada y devuelve el ``SavedCall`` persistido."""
        now = self._clock()
        when = now.strftime("%d/%m/%Y %H:%M")
        call = SavedCall(
            id=len(self._calls) + 1,
            created_at=now.isoformat(timespec="seconds"),
            business_name=config.business_name,
            vertical=config.vertical.value,
            name=captured.name,
            phone=captured.phone,
            reason=captured.reason,
            urgent=captured.urgent,
            outcome=captured.outcome.value,
            whatsapp_message=build_whatsapp_message(captured, config, when=when),
        )
        self._calls.append(call)
        self._persist()
        return call

    def all(self) -> list[SavedCall]:
        """Todas las llamadas, de la más reciente a la más antigua."""
        return list(reversed(self._calls))

    def count(self) -> int:
        return len(self._calls)
