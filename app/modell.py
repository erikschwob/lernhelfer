"""Verbindung zum Sprachmodell: Text → Vektor (embed) und Prompt → Antwort (chat).

Zwei Schnittstellen, wählbar über MODELL_API:
  ollama – Ollama (Vorgabe)
  openai – alles, was die OpenAI-Schnittstelle nachbildet: LM Studio, llama.cpp-Server, vLLM, LocalAI …
"""
import json
from collections.abc import Callable

import httpx

from . import einstellungen as E


class ModellFehler(Exception):
    """Fehler mit einer Meldung, die man Benutzern zeigen kann."""


def _senden(pfad: str, daten: dict | None = None, timeout: float = 300) -> dict:
    kopf = {"Authorization": f"Bearer {E.MODELL_SCHLUESSEL}"} if E.MODELL_SCHLUESSEL else {}
    try:
        r = httpx.request("POST" if daten else "GET", f"{E.MODELL_URL}{pfad}", json=daten, headers=kopf, timeout=timeout)
    except httpx.TimeoutException:
        raise ModellFehler("Das Modell hat zu lange nicht geantwortet. Hilft oft: ein kleineres Modell in .env eintragen.")
    except (httpx.HTTPError, httpx.InvalidURL):
        raise ModellFehler("Das Sprachmodell ist nicht erreichbar. Läuft es, und stimmt MODELL_URL in .env?")
    if r.status_code == 404:
        raise ModellFehler("Modell nicht gefunden. Ist es geladen, und stimmt der Name in .env?")
    if r.is_error:
        raise ModellFehler(f"Das Sprachmodell meldet Fehler {r.status_code}.")
    try:
        return r.json()
    except ValueError:
        raise ModellFehler("Unerwartete Antwort. Passt MODELL_API in .env zum verwendeten Programm?")


def embed(texte: list[str]) -> list[list[float]]:
    daten = {"model": E.EMBED_MODELL, "input": texte}
    try:
        if E.MODELL_API == "openai":
            zeilen = _senden("/v1/embeddings", daten)["data"]
            return [z["embedding"] for z in sorted(zeilen, key=lambda z: z["index"])]
        return _senden("/api/embed", daten)["embeddings"]
    except KeyError:
        raise ModellFehler("Unerwartete Antwort. Passt MODELL_API in .env zum verwendeten Programm?")


def chat(system: str, frage: str, modell: str | None = None) -> str:
    nachrichten = [{"role": "system", "content": system}, {"role": "user", "content": frage}]
    name = modell or E.MODELL
    try:
        if E.MODELL_API == "openai":
            r = _senden("/v1/chat/completions", {"model": name, "messages": nachrichten, "temperature": 0.2})
            return (r["choices"][0]["message"]["content"] or "").strip()
        r = _senden("/api/chat", {"model": name, "messages": nachrichten, "stream": False,
                                  "options": {"temperature": 0.2, "num_ctx": 8192}})
        return r["message"]["content"].strip()
    except (KeyError, IndexError):
        raise ModellFehler("Unerwartete Antwort. Passt MODELL_API in .env zum verwendeten Programm?")


def modelle() -> list[str]:
    """Namen der Modelle, die der Modell-Server anbietet."""
    if E.MODELL_API == "openai":
        return [m["id"] for m in _senden("/v1/models", timeout=5).get("data", [])]
    return [m["name"] for m in _senden("/api/tags", timeout=5).get("models", [])]


def vorhanden(name: str, liste: list[str]) -> bool:
    return name in liste or f"{name}:latest" in liste


def laden(name: str, melden: Callable[[int], None]) -> None:
    """Lässt Ollama ein Modell herunterladen und meldet den Fortschritt in Prozent."""
    try:
        with httpx.stream("POST", f"{E.MODELL_URL}/api/pull", json={"model": name}, timeout=httpx.Timeout(10, read=300)) as r:
            if r.is_error:
                raise ModellFehler(f"Ollama meldet Fehler {r.status_code} beim Laden von {name}.")
            stand: dict[str, tuple[int, int]] = {}
            for zeile in r.iter_lines():
                d = json.loads(zeile) if zeile.strip() else {}
                if "error" in d:
                    raise ModellFehler(f"{name} lässt sich nicht laden. Stimmt der Name, und reicht der Speicherplatz?")
                if d.get("total"):      # ein Modell besteht aus mehreren Teilen
                    stand[d.get("digest", "")] = (d.get("completed", 0), d["total"])
                    melden(100 * sum(a for a, _ in stand.values()) // sum(b for _, b in stand.values()))
    except (httpx.HTTPError, httpx.InvalidURL, ValueError):
        raise ModellFehler("Der Download wurde unterbrochen. Noch einmal klicken setzt ihn fort.")
