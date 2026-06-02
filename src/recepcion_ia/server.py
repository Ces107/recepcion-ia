"""Servidor de la demo: API + la página "tablet" que se enseña al cliente.

Corre en local sin cuentas de pago. Las sesiones viven en memoria; cada llamada
terminada se registra en ``data/calls.json`` y aparece en el panel de llamadas.
"""

from __future__ import annotations

import secrets
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from recepcion_ia.agent import ReceptionistAgent
from recepcion_ia.config import Vertical, available_verticals, get_vertical_config
from recepcion_ia.llm import build_live_stylist
from recepcion_ia.storage import CallStore

_WEB_DIR = Path(__file__).resolve().parents[2] / "web"
_DEFAULT_DATA = Path(__file__).resolve().parents[2] / "data" / "calls.json"


class SessionRequest(BaseModel):
    vertical: Vertical
    business_name: str = Field(min_length=1, max_length=120)


class SessionResponse(BaseModel):
    session_id: str
    reply: str


class MessageRequest(BaseModel):
    session_id: str
    text: str = Field(min_length=1, max_length=1000)


class MessageResponse(BaseModel):
    reply: str
    finished: bool
    saved_call_id: int | None = None


def create_app(*, data_path: Path | None = None, use_live: bool = True) -> FastAPI:
    """Construye la app. ``use_live`` intenta el modo LLM si hay clave; si no, scripted."""
    app = FastAPI(title="Recepción IA", version="0.1.0")
    store = CallStore(data_path or _DEFAULT_DATA)
    sessions: dict[str, ReceptionistAgent] = {}

    @app.get("/api/verticals")
    def list_verticals() -> dict[str, list[str]]:
        return {"verticals": [v.value for v in available_verticals()]}

    @app.post("/api/session", response_model=SessionResponse)
    def new_session(req: SessionRequest) -> SessionResponse:
        config = get_vertical_config(req.vertical, business_name=req.business_name)
        stylist = build_live_stylist(config) if use_live else None
        agent = ReceptionistAgent(config, stylist=stylist)
        session_id = secrets.token_hex(8)
        sessions[session_id] = agent
        turn = agent.start()
        return SessionResponse(session_id=session_id, reply=turn.reply)

    @app.post("/api/message", response_model=MessageResponse)
    def post_message(req: MessageRequest) -> MessageResponse:
        agent = sessions.get(req.session_id)
        if agent is None:
            raise HTTPException(status_code=404, detail="Sesión no encontrada")
        turn = agent.respond(req.text)
        saved_id: int | None = None
        if turn.finished and turn.captured is not None:
            saved = store.record(turn.captured, agent.config)
            saved_id = saved.id
            sessions.pop(req.session_id, None)
        return MessageResponse(
            reply=turn.reply, finished=turn.finished, saved_call_id=saved_id
        )

    @app.get("/api/calls")
    def list_calls() -> dict[str, object]:
        return {
            "count": store.count(),
            "calls": [call.__dict__ for call in store.all()],
        }

    if _WEB_DIR.exists():

        @app.get("/")
        def index() -> FileResponse:
            return FileResponse(_WEB_DIR / "index.html")

        app.mount("/", StaticFiles(directory=str(_WEB_DIR), html=True), name="web")

    return app


app = create_app()


def main() -> None:
    """Punto de entrada: ``recepcion-ia`` lanza el servidor de la demo."""
    import uvicorn

    print("Recepción IA — demo en http://localhost:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
