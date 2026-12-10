"""Alle Einstellungen kommen aus Umgebungsvariablen (.env), damit der Code ohne Änderung überall läuft."""
import os

DATENBANK_URL = os.environ.get("DATENBANK_URL", "postgresql://lernhelfer:lernhelfer@localhost:5432/lernhelfer")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434").rstrip("/")
MODELL = os.environ.get("MODELL", "gemma4:12b")
EMBED_MODELL = os.environ.get("EMBED_MODELL", "bge-m3")
TREFFER = int(os.environ.get("TREFFER", "4"))
LERNTEXTE = os.environ.get("LERNTEXTE", "/lerntexte")
