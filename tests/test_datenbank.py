"""Tests gegen eine echte PostgreSQL/pgvector-Datenbank (Ersatz-Embeddings, kein Modell nötig)."""
import psycopg
import pytest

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


def test_ganzer_fragesatz_volltext_locker_findet_streng_nicht(db):
    einlesen(str(WURZEL / "lerntexte"), embed=fake_embed)
    frage = "Wie finde ich eigentlich Kunden ohne Bestellung?"
    assert suchen(frage, "volltext_streng", embed=fake_embed) == []
    assert suchen(frage, "volltext", embed=fake_embed)[0].quelle == "10-sql-join.md"


def test_sonderzeichen_und_leere_frage_brechen_die_suche_nicht(db):
    einlesen(str(WURZEL / "lerntexte"), embed=fake_embed)
    for frage in ("a & b | !c:* <-> 'x' \\", "'; DROP TABLE abschnitt; --", "der die das", "&"):
        suchen(frage, "volltext", embed=fake_embed)
        assert suchen(frage, "beides", embed=fake_embed)


def test_embedding_modell_mit_anderer_laenge(db):
    klein = lambda texte: [v[:384] for v in fake_embed(texte)]
    einlesen(str(WURZEL / "lerntexte"), embed=klein)
    assert suchen("Schleife", "vektor", k=2, embed=klein)


def test_leerer_ordner_laesst_datenbank_stehen(db, tmp_path):
    n = einlesen(str(WURZEL / "lerntexte"), embed=fake_embed)
    with pytest.raises(ValueError):
        einlesen(str(tmp_path), embed=fake_embed)
    with psycopg.connect(db) as c:
        assert c.execute("SELECT count(*) FROM abschnitt").fetchone()[0] == n
