"""Alle Einstellungen kommen aus Umgebungsvariablen (.env), damit der Code ohne Änderung überall läuft."""
import os


def _wert(name: str, vorgabe: str) -> str:
    return os.environ.get(name) or vorgabe


DATENBANK_URL = _wert("DATENBANK_URL", "postgresql://lernhelfer:lernhelfer@localhost:5432/lernhelfer")
MODELL_API = _wert("MODELL_API", "ollama")           # ollama | openai
# OLLAMA_URL ist der frühere Name und gilt weiter.
MODELL_URL = _wert("MODELL_URL", _wert("OLLAMA_URL", "http://localhost:11434")).rstrip("/").removesuffix("/v1")
MODELL_SCHLUESSEL = _wert("MODELL_SCHLUESSEL", "")   # nur nötig, wenn der Modell-Server einen verlangt
MODELL = _wert("MODELL", "gemma4:12b")
EMBED_MODELL = _wert("EMBED_MODELL", "bge-m3")
TREFFER = int(_wert("TREFFER", "4"))
LERNTEXTE = _wert("LERNTEXTE", "/lerntexte")
# Unter diesen Namen darf die Seite aufgerufen werden (ohne Port, durch Komma getrennt).
ERLAUBTE_HOSTS = [h.strip() for h in _wert("ERLAUBTE_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]

if MODELL_API not in ("ollama", "openai"):
    raise SystemExit("MODELL_API muss „ollama“ oder „openai“ sein")
