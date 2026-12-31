"""Webseite, Darstellung und Bereitschaftsprüfung (ohne Modell und ohne Datenbank)."""
import psycopg
import pytest
from fastapi.testclient import TestClient

from app import einstellungen as E
from app import main
from app.modell import ModellFehler
from app.pruefen import pruefen
from app.seite import antwort_html, bereitschaft_html, formatieren
from app.suche import Treffer

T = Treffer("03-schleifen.md", "for-Schleife", "for läuft über <b>…", 0.9)
web = TestClient(main.app, base_url="http://127.0.0.1:8765")


def test_formatieren_maskiert_html():
    assert "<script>" not in formatieren("<script>x</script> `<i>` **<u>**\n```\n<img>\n```")
    assert formatieren('" onmouseover="x') == "<p>&quot; onmouseover=&quot;x</p>"


def test_formatieren_code_fett_und_belege():
    html = formatieren("Nimm **for** und `liste[1]` [1] [9]\n```python\nx = a[1]\n```", anzahl=2)
    assert "<b>for</b>" in html and "<code>liste[1]</code>" in html and "<pre><code>x = a[1]</code></pre>" in html
    assert html.count('href="#q1"') == 1 and "[9]" in html and "#q9" not in html


def test_formatieren_aufzaehlung():
    assert formatieren("*   eins\n* **zwei**") == "<p>• eins<br>• <b>zwei</b></p>"
    assert formatieren("- `int` 42\n- `str` a - b") == "<p>• <code>int</code> 42<br>• <code>str</code> a - b</p>"


def test_formatieren_offener_codeblock():
    assert formatieren("```python\nx = 1") == "<pre><code>x = 1</code></pre>"


def test_tipp_versteckt_textstellen_mit_der_loesung():
    r = {"antwort": "Denk an [1]", "quellen": [T], "treffer": [T]}
    assert "<details>" in antwort_html(r, "B") and "<details>" not in antwort_html(r, "A")
    assert antwort_html(r, "A").count("in der Antwort genutzt") == 1


def test_frage_zeigt_antwort_und_quelle(monkeypatch):
    monkeypatch.setattr(main, "antworten", lambda f, m: {"antwort": f"{m}: so geht es [1]", "quellen": [T], "treffer": [T]})
    r = web.post("/", data={"frage": "<b>Wie?", "modus": "B"})
    assert r.status_code == 200 and "B: so geht es" in r.text and 'id="q1" class="quelle genutzt"' in r.text
    assert "&lt;b&gt;Wie?" in r.text and "<b>Wie?" not in r.text


@pytest.mark.parametrize("fehler, text", [
    (ModellFehler("Modell weg"), "Modell weg"),
    (psycopg.OperationalError("host=geheim"), "Datenbank ist nicht erreichbar"),
    (psycopg.errors.DataException("dims"), "neu einlesen"),
])
def test_fehler_ohne_interna(monkeypatch, fehler, text):
    def kaputt(*a):
        raise fehler
    monkeypatch.setattr(main, "antworten", kaputt)
    r = web.post("/", data={"frage": "Wie?"})
    assert r.status_code == 200 and text in r.text and "geheim" not in r.text


def test_einlesen_leitet_zu_den_lerntexten(monkeypatch):
    aufrufe = []
    monkeypatch.setattr(main, "einlesen", lambda: aufrufe.append(1))
    r = web.post("/einlesen", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/lerntexte" and aufrufe == [1]


def test_fremde_webseite_darf_nichts_ausloesen(monkeypatch):
    monkeypatch.setattr(main, "einlesen", lambda: pytest.fail("darf nicht laufen"))
    for herkunft in ("cross-site", "same-site"):
        assert web.post("/einlesen", headers={"Sec-Fetch-Site": herkunft}).status_code == 403


def test_herkunft_ohne_sec_fetch_site(monkeypatch):
    monkeypatch.setattr(main, "einlesen", lambda: 1)
    senden = lambda **kopf: web.post("/einlesen", headers=kopf, follow_redirects=False).status_code
    assert senden(Origin="http://boese.example") == 403 and senden(Origin="null") == 403
    assert senden(Origin="http://127.0.0.1:8765") == 303 and senden() == 303


def test_fremder_hostname_wird_abgelehnt():
    for pfad in ("/einrichtung", "/lerntexte"):
        assert web.get(pfad, headers={"Host": "boese.example:8765"}).status_code == 400
    assert web.get("/einrichtung", headers={"Host": "localhost:8765"}).status_code == 200


def test_lerntexte_anzeigen(monkeypatch, tmp_path):
    (tmp_path / "a.md").write_text("# Titel\n## Eins\n<script>x</script>\n## Zwei\ny", encoding="utf-8")
    (tmp_path / "geheim.txt").write_text("nein")
    monkeypatch.setattr(E, "LERNTEXTE", str(tmp_path)); monkeypatch.setattr(main, "anzahl_abschnitte", lambda: 1)
    r = web.get("/lerntexte").text
    assert "Eins, Zwei" in r and "Im Ordner sind 2 Abschnitte, eingelesen sind 1" in r and "geheim" not in r
    r = web.get("/lerntexte/a.md")
    assert "&lt;script&gt;x" in r.text and "<script>x" not in r.text
    for name in ("geheim.txt", "..%2Fgeheim.txt", "fehlt.md"):
        assert web.get(f"/lerntexte/{name}").status_code == 404


def test_einrichtung_wird_ausgeliefert():
    assert "Welches Modell passt" in web.get("/einrichtung").text


def test_modelle_laden(monkeypatch):
    geladen = []

    def laden(name, melden):
        melden(50); geladen.append(name)
        if name == "kaputt":
            raise ModellFehler("Speicher voll")

    class Sofort:       # Thread-Ersatz: läuft gleich
        def __init__(self, target, args, daemon): self.los = lambda: target(*args)
        def start(self): self.los()
    monkeypatch.setattr(main.modell, "laden", laden); monkeypatch.setattr(main.threading, "Thread", Sofort)
    monkeypatch.setattr(main, "fehlende_modelle", lambda: ["klein", "bge-m3"])
    assert web.post("/modelle-laden", follow_redirects=False).status_code == 303
    assert geladen == ["klein", "bge-m3"] and web.get("/fortschritt").json()["laeuft"] is False
    monkeypatch.setattr(main, "fehlende_modelle", lambda: ["kaputt", "bge-m3"])
    web.post("/modelle-laden", follow_redirects=False)
    assert geladen[-1] == "kaputt" and web.get("/fortschritt").json()["fehler"] == "Speicher voll"
    main.download.update(laeuft=True)
    web.post("/modelle-laden", follow_redirects=False)      # zweiter Klick startet nichts doppelt
    assert geladen[-1] == "kaputt" and len(geladen) == 3
    main.download.update(laeuft=False, fehler="")


def test_pruefen_meldet_fehlendes_modell(monkeypatch):
    monkeypatch.setattr(E, "MODELL", "gross"); monkeypatch.setattr(E, "EMBED_MODELL", "bge-m3")
    r = pruefen(modelle=lambda: ["bge-m3:latest"], anzahl=lambda: 0)
    assert [ok for ok, _ in r] == [True, False, True, False]
    html = bereitschaft_html(r)
    assert 'action="/modelle-laden"' in html and 'action="/einlesen"' not in html      # erst Modell laden, dann einlesen
    assert 'value="40"' in bereitschaft_html(r, {"laeuft": True, "modell": "gross", "prozent": 40})
    r = pruefen(modelle=lambda: ["gross", "bge-m3:latest"], anzahl=lambda: 0)
    assert 'action="/einlesen"' in bereitschaft_html(r)
    r = pruefen(modelle=lambda: ["gross", "bge-m3:latest"], anzahl=lambda: 47)
    assert bereitschaft_html(r) == ""
