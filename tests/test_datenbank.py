"""Tests gegen eine echte PostgreSQL/pgvector-Datenbank (Ersatz-Embeddings, kein Modell nötig)."""
import psycopg

from app.einlesen import einlesen
from app.suche import suchen
from tests.conftest import WURZEL, fake_embed


def test_einlesen_alle_lerntexte(db):
    n = einlesen(str(WURZEL / "lerntexte"), embed=fake_embed)
    with psycopg.connect(db) as c:
        assert c.execute("SELECT count(*), count(DISTINCT quelle) FROM abschnitt").fetchone() == (n, 13)
    assert n >= 40
    assert einlesen(str(WURZEL / "lerntexte"), embed=fake_embed) == n  # zweimal einlesen = gleich viele (kein Doppeln)


def test_drei_sucharten_finden_die_richtige_quelle(db):
    einlesen(str(WURZEL / "lerntexte"), embed=fake_embed)
    for art in ("vektor", "volltext", "beides"):
        t = suchen("LEFT JOIN Kunden ohne Bestellung", art, k=3, embed=fake_embed)
        assert t and t[0].quelle == "10-sql-join.md", (art, [x.quelle for x in t])


def test_volltext_versteht_deutsche_wortformen(db):
    einlesen(str(WURZEL / "lerntexte"), embed=fake_embed)
    t = suchen("Transaktion", "volltext", k=3, embed=fake_embed)  # Text sagt „Transaktionen“
    assert any(x.quelle == "12-sql-aendern-transaktionen.md" for x in t)


def test_k_begrenzt_und_unbekanntes_liefert_leer_im_volltext(db):
    einlesen(str(WURZEL / "lerntexte"), embed=fake_embed)
    assert len(suchen("Schleife", "vektor", k=2, embed=fake_embed)) == 2
    assert suchen("Quantenchromodynamik", "volltext", embed=fake_embed) == []
