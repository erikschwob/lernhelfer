"""Einheiten-Tests ohne Datenbank und ohne Modell."""
from app.antwort import antworten, quellen_im_text, system_prompt
from app.einlesen import zerlegen
from app.suche import Treffer

T = [Treffer("03-schleifen.md", "for-Schleife", "for läuft über …", 0.9),
     Treffer("03-schleifen.md", "while-Schleife", "while wiederholt …", 0.8)]


def test_zerlegen_an_ueberschriften():
    text = "# Titel\n\nVorspann.\n\n## Eins\nA\n\n## Zwei\nB\n\n## Leer\n\n"
    assert zerlegen(text, "x.md") == [("Titel", "Vorspann."), ("Eins", "A"), ("Zwei", "B")]


def test_zerlegen_codeblock_mit_raute_bleibt_ganz():
    text = "# T\n## Code\n```python\n# Kommentar\nx = 1\n```\n"
    assert zerlegen(text, "x.md") == [("Code", "```python\n# Kommentar\nx = 1\n```")]


def test_prompt_enthaelt_nummerierte_stellen_und_modus():
    a, b = system_prompt("A", T), system_prompt("B", T)
    assert "[1] for-Schleife (03-schleifen.md)" in a and "[2] while-Schleife" in a
    assert "Verrate die Lösung NICHT" in b and "Verrate die Lösung NICHT" not in a


def test_quellen_im_text():
    assert quellen_im_text("Nimm while [2].", T) == [T[1]]
    assert quellen_im_text("ohne Quelle", T) == []
    assert quellen_im_text("[7] gibt es nicht", T) == []


def test_antworten_ohne_treffer_fragt_modell_nicht():
    def chat(*a):
        raise AssertionError("Modell darf nicht gefragt werden")
    r = antworten("Was ist Java?", suche=lambda f, art: [], chat=chat)
    assert r["antwort"].startswith("Dazu steht nichts")


def test_antworten_reicht_modus_und_quellen_durch():
    gesehen = {}
    def chat(system, frage, modell):
        gesehen["system"] = system
        return "Mit for [1]."
    r = antworten("Schleife?", "B", suche=lambda f, art: T, chat=chat)
    assert "NICHT" in gesehen["system"] and r["quellen"] == [T[0]]


def test_dreissig_fragen_wohlgeformt():
    from pathlib import Path
    from messung.fragen import FRAGEN
    dateien = {p.name for p in Path("lerntexte").glob("*.md")}
    assert len(FRAGEN) == 30
    for f in FRAGEN:
        assert f["muss"], f["frage"]
        assert f["quelle"] is None or f["quelle"] in dateien, f["quelle"]


def test_leere_modellantwort_wird_gemeldet():
    r = antworten("Schleife?", suche=lambda f, art: T, chat=lambda *a: " ")
    assert "keine Antwort" in r["antwort"] and r["quellen"] == []
