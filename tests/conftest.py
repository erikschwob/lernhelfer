"""Gemeinsame Test-Hilfen: Ersatz-Embeddings ohne Ollama und eine leere Test-Datenbank."""
import hashlib, math, os, re
from pathlib import Path

import psycopg
import pytest

WURZEL = Path(__file__).resolve().parents[1]


def fake_embed(texte):
    """Bag-of-Words-Vektor: jedes Wort wird per Hash auf eine von 1024 Stellen gezählt, dann normiert.
    Gleiche Wörter → ähnliche Vektoren. Reicht, um die SQL-Suche ohne Modell zu testen."""
    out = []
    for t in texte:
        v = [0.0] * 1024
        for w in re.findall(r"\w+", t.lower()):
            v[int(hashlib.md5(w.encode()).hexdigest(), 16) % 1024] += 1
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        out.append([x / n for x in v])
    return out


@pytest.fixture
def db(monkeypatch):
    url = os.environ.get("TEST_DATENBANK_URL")
    if not url:
        pytest.skip("TEST_DATENBANK_URL nicht gesetzt (pgvector-Datenbank für Tests)")
    with psycopg.connect(url, autocommit=True) as c:
        c.execute("DROP TABLE IF EXISTS abschnitt")
        c.execute((WURZEL / "app/schema.sql").read_text())
    from app import einstellungen
    monkeypatch.setattr(einstellungen, "DATENBANK_URL", url)
    return url
