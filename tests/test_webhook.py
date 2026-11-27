import hashlib
import hmac
import json

from fastapi.testclient import TestClient

from gta6bot import webhook


def _sign(body: bytes, secret: str = "segredo") -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def test_verificacao_do_webhook(settings):
    client = TestClient(webhook.create_app(settings))
    ok = client.get("/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "token-teste",
                                        "hub.challenge": "123"})
    assert ok.status_code == 200 and ok.text == "123"
    bad = client.get("/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "errado",
                                         "hub.challenge": "123"})
    assert bad.status_code == 403


def test_rejeita_assinatura_invalida(settings):
    client = TestClient(webhook.create_app(settings))
    resp = client.post("/webhook", content=b"{}", headers={"X-Hub-Signature-256": "sha256=abc"})
    assert resp.status_code == 401


def test_extrai_eventos_e_ignora_proprios():
    payload = {"entry": [{
        "changes": [
            {"field": "comments", "value": {"id": "c1", "text": "Quando lança?", "from": {"id": "1"}}},
            {"field": "comments", "value": {"id": "c2", "text": "valeu!", "from": {"id": "999"}}},
        ],
        "messaging": [
            {"sender": {"id": "55"}, "message": {"mid": "m1", "text": "É oficial?"}},
            {"sender": {"id": "999"}, "message": {"mid": "m2", "text": "eco", "is_echo": True}},
        ],
    }]}
    events = webhook.extract_events(payload, own_id="999")
    assert [(e["kind"], e["id"]) for e in events] == [("comment", "c1"), ("dm", "m1")]


def test_post_valido_agenda_resposta(settings, monkeypatch):
    calls = []

    class FakeWriter:
        def __init__(self, *_):
            pass

        def write_reply(self, text, faq):
            assert "não oficial" in faq.lower() or "fã" in faq.lower()
            return "Somos uma página de fã 😉"

    class FakeIG:
        def __init__(self, *_):
            pass

        def send_dm(self, recipient, text):
            calls.append((recipient, text))

    monkeypatch.setattr(webhook, "AIWriter", FakeWriter)
    monkeypatch.setattr(webhook, "InstagramClient", FakeIG)
    client = TestClient(webhook.create_app(settings))
    body = json.dumps({"entry": [{"messaging": [
        {"sender": {"id": "55"}, "message": {"mid": "m1", "text": "Essa página é oficial?"}}]}]}).encode()
    resp = client.post("/webhook", content=body, headers={"X-Hub-Signature-256": _sign(body)})
    assert resp.json() == {"received": 1}
    assert calls == [("55", "Somos uma página de fã 😉")]
