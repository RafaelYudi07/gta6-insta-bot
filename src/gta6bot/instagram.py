"""Cliente mínimo da API oficial do Instagram (Graph API, login do Instagram).

Documentação: https://developers.facebook.com/docs/instagram-platform
"""
import logging
import time

import httpx

from gta6bot.config import Settings

log = logging.getLogger(__name__)

MAX_CAPTION = 2200
MAX_HASHTAGS = 30


class InstagramError(RuntimeError):
    pass


def clamp_caption(text: str) -> str:
    """Respeita os limites do Instagram: 2.200 caracteres e 30 hashtags."""
    words, tags = [], 0
    for word in text.split(" "):
        if word.startswith("#"):
            tags += 1
            if tags > MAX_HASHTAGS:
                continue
        words.append(word)
    return " ".join(words)[:MAX_CAPTION]


class InstagramClient:
    def __init__(self, settings: Settings, http: httpx.Client | None = None):
        self.user_id = settings.ig_user_id
        self.token = settings.ig_access_token
        self.base = f"{settings.graph_api_host}/{settings.graph_api_version}"
        self.http = http or httpx.Client(timeout=30)

    def _call(self, method: str, path: str, **kwargs) -> dict:
        params = kwargs.pop("params", {}) | {"access_token": self.token}
        resp = self.http.request(method, f"{self.base}/{path}", params=params, **kwargs)
        data = resp.json() if resp.content else {}
        if resp.status_code >= 400 or "error" in data:
            raise InstagramError(f"{resp.status_code}: {data.get('error', data)}")
        return data

    # ---------- publicação ----------
    def publish_image(self, image_url: str, caption: str, wait_seconds: int = 60) -> str:
        """Fluxo oficial em 2 passos: cria o contêiner e depois publica."""
        container = self._call(
            "POST", f"{self.user_id}/media",
            params={"image_url": image_url, "caption": clamp_caption(caption)},
        )["id"]
        deadline = time.time() + wait_seconds
        while time.time() < deadline:
            status = self._call("GET", container, params={"fields": "status_code"}).get("status_code")
            if status == "FINISHED":
                break
            if status in {"ERROR", "EXPIRED"}:
                raise InstagramError(f"Contêiner {container} terminou com status {status}")
            time.sleep(3)
        media = self._call("POST", f"{self.user_id}/media_publish", params={"creation_id": container})
        log.info("Post publicado: %s", media["id"])
        return media["id"]

    # ---------- interação ----------
    def reply_to_comment(self, comment_id: str, message: str) -> dict:
        return self._call("POST", f"{comment_id}/replies", params={"message": message})

    def send_dm(self, recipient_id: str, text: str) -> dict:
        # Só é permitido responder dentro da janela de 24h após a mensagem do usuário
        return self._call(
            "POST", f"{self.user_id}/messages",
            json={"recipient": {"id": recipient_id}, "message": {"text": text}},
        )

    def refresh_token(self) -> str:
        """Renova o token de longa duração (válido por 60 dias). Rode a cada ~50 dias."""
        resp = self.http.get(
            "https://graph.instagram.com/refresh_access_token",
            params={"grant_type": "ig_refresh_token", "access_token": self.token},
        )
        resp.raise_for_status()
        return resp.json()["access_token"]
