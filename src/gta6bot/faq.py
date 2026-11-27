"""Base de conhecimento (FAQ) com uma busca simples por palavras-chave."""
import re
import unicodedata
from pathlib import Path

import yaml


def _tokens(text: str) -> set[str]:
    text = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return {w for w in re.findall(r"[a-z0-9]+", text) if len(w) > 2}


class FAQ:
    def __init__(self, entries: list[dict]):
        self.entries = entries

    @classmethod
    def load(cls, path: str = "data/faq.yaml") -> "FAQ":
        entries = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or []
        # Entradas ainda não preenchidas não podem virar resposta para o público
        return cls([e for e in entries if not str(e["resposta"]).startswith("ATUALIZE")])

    def top(self, question: str, k: int = 5) -> list[dict]:
        """Escolhe as k entradas mais parecidas com a pergunta (um "RAG" bem simples)."""
        q = _tokens(question)
        scored = sorted(
            self.entries,
            key=lambda e: len(q & _tokens(e["pergunta"] + " " + e["resposta"])),
            reverse=True,
        )
        return scored[:k]

    def as_context(self, question: str, k: int = 5) -> str:
        return "\n".join(f"P: {e['pergunta']}\nR: {e['resposta']}" for e in self.top(question, k))
