"""Servidor FastAPI: recebe webhooks do Instagram e responde comentários/DMs com IA.

Também serve as imagens geradas em /media, porque a API do Instagram precisa
baixar a imagem de uma URL pública no momento da publicação.
"""
import hashlib
import hmac
import json
import logging
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from gta6bot.ai import AIWriter
from gta6bot.config import Settings, get_settings
from gta6bot.faq import FAQ
from gta6bot.instagram import InstagramClient
from gta6bot.storage import Storage

log = logging.getLogger(__name__)


def verify_signature(body: bytes, header: str | None, app_secret: str) -> bool:
    """Confere o cabeçalho X-Hub-Signature-256 enviado pela Meta."""
    if not header or not header.startswith("sha256=") or not app_secret:
        return False
    expected = hmac.new(app_secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header.removeprefix("sha256="))


def extract_events(payload: dict, own_id: str) -> list[dict]:
    """Transforma o JSON do webhook numa lista simples de eventos para responder."""
    events = []
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            if change.get("field") != "comments":
                continue
            if value.get("from", {}).get("id") == own_id:  # não responder a si mesmo
                continue
            events.append({"kind": "comment", "id": value.get("id"), "text": value.get("text", "")})
        for msg in entry.get("messaging", []):
            message = msg.get("message", {})
            if not message.get("text") or message.get("is_echo"):
                continue
            events.append({
                "kind": "dm", "id": message.get("mid"),
                "sender": msg.get("sender", {}).get("id"), "text": message["text"],
            })
    return [e for e in events if e["id"] and e["text"].strip()]


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="GTA VI Fan Bot")
    storage = Storage(settings.database_path)
    faq = FAQ.load()

    Path(settings.cards_dir).mkdir(parents=True, exist_ok=True)
    app.mount("/media", StaticFiles(directory=settings.cards_dir), name="media")

    def handle(event: dict) -> None:
        if not storage.first_time_seeing(event["id"]):
            return  # a Meta pode reenviar o mesmo evento
        try:
            reply = AIWriter(settings).write_reply(event["text"], faq.as_context(event["text"]))
            if not reply:
                return
            ig = InstagramClient(settings)
            if event["kind"] == "comment":
                ig.reply_to_comment(event["id"], reply)
            else:
                ig.send_dm(event["sender"], reply)
        except Exception:
            log.exception("Falha ao responder evento %s", event["id"])

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/webhook", response_class=PlainTextResponse)
    def verify(
        mode: str = Query(alias="hub.mode"),
        token: str = Query(alias="hub.verify_token"),
        challenge: str = Query(alias="hub.challenge"),
    ) -> str:
        """Handshake que a Meta faz ao cadastrar o webhook."""
        if mode == "subscribe" and hmac.compare_digest(token, settings.webhook_verify_token):
            return challenge
        raise HTTPException(status_code=403, detail="token inválido")

    @app.post("/webhook")
    async def receive(request: Request, background: BackgroundTasks) -> dict:
        body = await request.body()
        if not verify_signature(body, request.headers.get("X-Hub-Signature-256"),
                                settings.meta_app_secret):
            raise HTTPException(status_code=401, detail="assinatura inválida")
        events = extract_events(json.loads(body), settings.ig_user_id)
        for event in events:
            background.add_task(handle, event)  # responde 200 rápido; a IA roda depois
        return {"received": len(events)}

    return app

