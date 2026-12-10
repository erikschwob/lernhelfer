"""Schmale Verbindung zu Ollama: Text → Vektor (embed) und Prompt → Antwort (chat)."""
import httpx

from . import einstellungen as E


def embed(texte: list[str]) -> list[list[float]]:
    r = httpx.post(f"{E.OLLAMA_URL}/api/embed", json={"model": E.EMBED_MODELL, "input": texte}, timeout=120)
    r.raise_for_status()
    return r.json()["embeddings"]


def chat(system: str, frage: str, modell: str | None = None) -> str:
    r = httpx.post(f"{E.OLLAMA_URL}/api/chat", timeout=300, json={
        "model": modell or E.MODELL, "stream": False,
        "options": {"temperature": 0.2, "num_ctx": 8192},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": frage}],
    })
    r.raise_for_status()
    return r.json()["message"]["content"]
