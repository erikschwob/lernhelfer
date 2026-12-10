"""Die Suche – drei Arten, damit man sie vergleichen kann (Messung: Vektor vs. Volltext vs. beides).

Kern ist eine einzige SQL-Abfrage: `ORDER BY embedding <=> frage_vektor` = „kleinster Kosinus-Abstand zuerst“.
"""
from dataclasses import dataclass

import psycopg

from . import einstellungen as E
from . import ollama


@dataclass
class Treffer:
    quelle: str
    ueberschrift: str
    inhalt: str
    wert: float


VEKTOR = """
    SELECT quelle, ueberschrift, inhalt, 1 - (embedding <=> %(v)s::vector) AS aehnlichkeit
    FROM abschnitt ORDER BY embedding <=> %(v)s::vector LIMIT %(k)s"""

VOLLTEXT = """
    SELECT quelle, ueberschrift, inhalt, ts_rank(volltext, q) AS rang
    FROM abschnitt, websearch_to_tsquery('german', %(t)s) q
    WHERE volltext @@ q ORDER BY rang DESC LIMIT %(k)s"""

# Beides: Reciprocal Rank Fusion – jede Liste vergibt 1/(60+Platz), die Summe entscheidet.
BEIDES = """
    WITH v AS (SELECT id, row_number() OVER (ORDER BY embedding <=> %(v)s::vector) AS platz
               FROM abschnitt ORDER BY embedding <=> %(v)s::vector LIMIT 20),
         t AS (SELECT id, row_number() OVER (ORDER BY ts_rank(volltext, q) DESC) AS platz
               FROM abschnitt, websearch_to_tsquery('german', %(t)s) q WHERE volltext @@ q LIMIT 20)
    SELECT a.quelle, a.ueberschrift, a.inhalt,
           coalesce(1.0/(60+v.platz), 0) + coalesce(1.0/(60+t.platz), 0) AS rrf
    FROM abschnitt a LEFT JOIN v ON v.id = a.id LEFT JOIN t ON t.id = a.id
    WHERE v.id IS NOT NULL OR t.id IS NOT NULL
    ORDER BY rrf DESC LIMIT %(k)s"""

ARTEN = {"vektor": VEKTOR, "volltext": VOLLTEXT, "beides": BEIDES}


def suchen(frage: str, art: str = "beides", k: int = E.TREFFER, embed=ollama.embed) -> list[Treffer]:
    v = str(embed([frage])[0]) if art != "volltext" else None
    with psycopg.connect(E.DATENBANK_URL) as db:
        zeilen = db.execute(ARTEN[art], {"v": v, "t": frage, "k": k}).fetchall()
    return [Treffer(*z) for z in zeilen]
