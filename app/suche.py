"""Die Suche – mehrere Arten, damit man sie vergleichen kann (siehe messung/).

Kern ist eine einzige SQL-Abfrage: `ORDER BY embedding <=> frage_vektor` = „kleinster Kosinus-Abstand zuerst“.
"""
from dataclasses import dataclass

import psycopg

from . import einstellungen as E
from . import modell


@dataclass
class Treffer:
    quelle: str
    ueberschrift: str
    inhalt: str
    wert: float


VEKTOR = """
    SELECT quelle, ueberschrift, inhalt, 1 - (embedding <=> %(v)s::vector) AS aehnlichkeit
    FROM abschnitt ORDER BY embedding <=> %(v)s::vector LIMIT %(k)s"""

# Volltext, streng: ALLE Wörter der Frage müssen im Abschnitt stehen. Bei ganzen Fragesätzen klappt das selten.
VOLLTEXT_STRENG = """
    SELECT quelle, ueberschrift, inhalt, ts_rank(volltext, q) AS rang
    FROM abschnitt, websearch_to_tsquery('german', %(t)s) q
    WHERE volltext @@ q ORDER BY rang DESC LIMIT %(k)s"""

# Volltext, locker: EIN gemeinsames Wort reicht, ts_rank sortiert (aus „a & b“ wird „a | b“).
ODER = "replace(plainto_tsquery('german', %(t)s)::text, '&', '|')::tsquery"
VOLLTEXT = f"""
    SELECT quelle, ueberschrift, inhalt, ts_rank(volltext, q) AS rang
    FROM abschnitt, (SELECT {ODER} AS q) AS suchworte
    WHERE volltext @@ q ORDER BY rang DESC, id LIMIT %(k)s"""

# Beides: Reciprocal Rank Fusion – jede Liste vergibt 1/(60+Platz), die Summe entscheidet.
BEIDES = f"""
    WITH v AS (SELECT id, row_number() OVER (ORDER BY embedding <=> %(v)s::vector) AS platz
               FROM abschnitt ORDER BY embedding <=> %(v)s::vector LIMIT 20),
         t AS (SELECT id, row_number() OVER (ORDER BY ts_rank(volltext, q) DESC, id) AS platz
               FROM abschnitt, (SELECT {ODER} AS q) AS suchworte WHERE volltext @@ q ORDER BY platz LIMIT 20)
    SELECT a.quelle, a.ueberschrift, a.inhalt,
           coalesce(1.0/(60+v.platz), 0) + coalesce(1.0/(60+t.platz), 0) AS rrf
    FROM abschnitt a LEFT JOIN v ON v.id = a.id LEFT JOIN t ON t.id = a.id
    WHERE v.id IS NOT NULL OR t.id IS NOT NULL
    ORDER BY rrf DESC LIMIT %(k)s"""

ARTEN = {"vektor": VEKTOR, "volltext": VOLLTEXT, "volltext_streng": VOLLTEXT_STRENG, "beides": BEIDES}


def suchen(frage: str, art: str = "beides", k: int = E.TREFFER, embed=modell.embed) -> list[Treffer]:
    v = str(embed([frage])[0]) if art in ("vektor", "beides") else None
    with psycopg.connect(E.DATENBANK_URL) as db:
        zeilen = db.execute(ARTEN[art], {"v": v, "t": frage, "k": k}).fetchall()
    return [Treffer(*z) for z in zeilen]
