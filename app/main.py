"""Web-App: eine Seite mit Frage, Modus-Wahl und Antwort samt Quellen."""
from html import escape

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

from . import einstellungen as E
from .antwort import antworten

app = FastAPI(title="Lernhelfer")

SEITE = """<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Lernhelfer</title>
<style>
 body{{font:16px/1.5 system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;color:#1d2433;background:#f7f8fa}}
 h1{{font-size:1.4rem}} form{{display:grid;gap:.6rem}}
 textarea{{font:inherit;padding:.6rem;border:1px solid #c5cad3;border-radius:6px;min-height:4.5rem}}
 .zeile{{display:flex;gap:1rem;align-items:center;flex-wrap:wrap}}
 button{{font:inherit;padding:.5rem 1.2rem;border:0;border-radius:6px;background:#2357c6;color:#fff;cursor:pointer}}
 .antwort{{background:#fff;border:1px solid #dde1e8;border-radius:8px;padding:1rem;margin-top:1.2rem;white-space:pre-wrap}}
 details{{margin-top:.6rem;background:#fff;border:1px solid #dde1e8;border-radius:8px;padding:.5rem .8rem}}
 .quelle{{font-size:.9rem;color:#4a5263}} .genutzt{{border-left:4px solid #2357c6;padding-left:.5rem}}
 small{{color:#6b7280}}
</style></head><body>
<h1>Lernhelfer</h1>
<p><small>Antwortet nur aus den Lerntexten und zeigt, woher die Antwort stammt. Modell: {modell}</small></p>
<form method="post" action="/">
 <textarea name="frage" required placeholder="z. B. Wie unterscheiden sich while und for?">{frage}</textarea>
 <div class="zeile">
  <label><input type="radio" name="modus" value="A" {a}> Erklären</label>
  <label><input type="radio" name="modus" value="B" {b}> Nur Tipp (keine Lösung)</label>
  <button>Fragen</button>
 </div>
</form>{ergebnis}
</body></html>"""


def seite(frage="", modus="A", ergebnis=""):
    return SEITE.format(modell=escape(E.MODELL), frage=escape(frage), ergebnis=ergebnis,
                        a="checked" if modus == "A" else "", b="checked" if modus == "B" else "")


@app.get("/", response_class=HTMLResponse)
def start():
    return seite()


@app.post("/", response_class=HTMLResponse)
def fragen(frage: str = Form(...), modus: str = Form("A")):
    modus = "B" if modus == "B" else "A"
    try:
        r = antworten(frage[:1000], modus)
    except Exception as e:  # Modell oder Datenbank nicht erreichbar → verständliche Meldung statt 500
        return seite(frage, modus, f'<div class="antwort">Fehler: {escape(type(e).__name__)} – läuft Ollama/die Datenbank?</div>')
    genutzt = {(t.quelle, t.ueberschrift) for t in r["quellen"]}
    stellen = "".join(
        f'<div class="quelle {"genutzt" if (t.quelle, t.ueberschrift) in genutzt else ""}">'
        f"<b>[{n}] {escape(t.ueberschrift)}</b> – {escape(t.quelle)}<br>{escape(t.inhalt[:400])}</div><br>"
        for n, t in enumerate(r["treffer"], 1))
    html = (f'<div class="antwort">{escape(r["antwort"])}</div>'
            f"<details><summary>Gefundene Textstellen ({len(r['treffer'])})</summary>{stellen}</details>")
    return seite(frage, modus, html)


@app.get("/gesund")
def gesund():
    return {"ok": True}
