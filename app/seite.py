"""Darstellung: HTML der Webseite. Alles aus Modell und Lerntexten wird erst maskiert, dann formatiert."""
import re
from html import escape
from urllib.parse import quote

from . import einstellungen as E

BEISPIELE = ["Wie unterscheiden sich while und for?", "Wie finde ich Kunden ohne Bestellung?",
             "Was macht break in einer Schleife?"]

STIL = """
:root{color-scheme:light dark;--grund:#f4f6f4;--karte:#fff;--text:#1c2a24;--leise:#5a6a62;--rand:#d5ddd8;--ton:#17694a;--ton-text:#fff;--hell:#e4f0ea;--warn:#8a4b00}
@media(prefers-color-scheme:dark){:root{--grund:#121815;--karte:#1b2420;--text:#e5ece8;--leise:#9fb0a7;--rand:#33413a;--ton:#6cc79f;--ton-text:#0d1a14;--hell:#22342b;--warn:#f0b46a}}
*{box-sizing:border-box}
body{font:17px/1.6 system-ui,sans-serif;max-width:48rem;margin:0 auto;padding:2.5rem 1.1rem 4rem;color:var(--text);background:var(--grund)}
h1{font-size:1.9rem;line-height:1.2;margin:0 0 .3rem;letter-spacing:-.02em}
.leise{color:var(--leise);font-size:.93rem;margin:.2rem 0 1.4rem}
form{display:grid;gap:.9rem}
textarea{font:inherit;width:100%;padding:.8rem .9rem;border:1px solid var(--rand);border-radius:8px;min-height:5.5rem;background:var(--karte);color:inherit;resize:vertical}
:focus-visible{outline:3px solid var(--ton);outline-offset:2px}
.zeile{display:flex;gap:.6rem 1.4rem;align-items:center;flex-wrap:wrap}
label{cursor:pointer} input[type=radio]{accent-color:var(--ton)}
button{font:inherit;cursor:pointer;border-radius:8px;border:1px solid var(--rand);background:var(--karte);color:inherit;padding:.45rem .9rem}
button.haupt{background:var(--ton);color:var(--ton-text);border-color:var(--ton);font-weight:600;padding:.55rem 1.5rem}
button:disabled{opacity:.65;cursor:wait}
.beispiele{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:1rem}.beispiele button{font-size:.9rem;text-align:left}
section{background:var(--karte);border:1px solid var(--rand);border-radius:10px;padding:1.1rem 1.3rem;margin-top:1.6rem}
section h2{font-size:1.05rem;margin:0 0 .5rem}
.antwort p{margin:.5rem 0}
pre{background:var(--grund);border:1px solid var(--rand);border-radius:6px;padding:.7rem .9rem;overflow-x:auto;font-size:.88rem;line-height:1.5}
code{font-family:ui-monospace,Consolas,monospace;font-size:.92em}
a.beleg{color:var(--ton);font-weight:600;text-decoration:none}a.beleg:hover{text-decoration:underline}
.quelle{padding:.6rem 0;border-top:1px solid var(--rand);font-size:.94rem;scroll-margin-top:1rem}
.quelle:target{background:var(--hell)}
.quelle b{color:var(--ton)}.marke{margin-left:.5rem;white-space:nowrap;font-size:.8rem;color:var(--ton);background:var(--hell);border-radius:4px;padding:.1rem .5rem}
summary{cursor:pointer;font-weight:600}
section form{margin-top:1rem}section ul{list-style:none;padding:0}section form button{justify-self:start}
nav{display:flex;gap:1.2rem;margin-bottom:1.6rem;font-size:.95rem}nav a{color:var(--leise);text-decoration:none;padding-bottom:.15rem}
nav a:hover,nav a[aria-current]{color:var(--ton);border-bottom:2px solid var(--ton)}
a{color:var(--ton)}progress{width:100%;height:.9rem;accent-color:var(--ton)}pre.roh{white-space:pre-wrap;background:var(--karte);padding:1.1rem 1.3rem;font-size:.95rem}
.fehlt{color:var(--warn)} ul{padding-left:1.2rem;margin:.4rem 0}
"""

SKRIPT = """
document.querySelectorAll('form').forEach(f=>f.addEventListener('submit',()=>{
  const k=f.querySelector('button.haupt');k.disabled=true;k.textContent=k.dataset.warten}));
document.querySelectorAll('[data-frage]').forEach(k=>k.addEventListener('click',()=>{
  const t=document.querySelector('textarea');t.value=k.dataset.frage;t.focus()}));
document.querySelectorAll('a.beleg').forEach(a=>a.addEventListener('click',()=>{
  const d=document.querySelector('.quellen details');if(d)d.open=true}));
const b=document.querySelector('progress');if(b){const t=setInterval(async()=>{
  const d=await(await fetch('/fortschritt')).json();if(!d.laeuft){clearInterval(t);location.reload();return}
  b.value=d.prozent;document.querySelector('#stand').textContent=d.modell+': '+d.prozent+' %'},1000)}
addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
"""


def formatieren(text: str, anzahl: int = 0) -> str:
    """Kleines Markdown: Codeblöcke, `Code`, **fett**, Absätze und [n] als Sprungmarke zur Quelle."""
    teile = re.split(r"```[^\n]*\n(.*?)(?:```|\Z)", text, flags=re.S)
    html = []
    for i, teil in enumerate(teile):
        if i % 2:
            html.append(f"<pre><code>{escape(teil.rstrip())}</code></pre>")
            continue
        teil = re.sub(r"^[ \t]*[*-][ \t]+", "• ", teil, flags=re.M)    # Aufzählungen
        stuecke = re.split(r"`([^`\n]+)`", teil)       # ungerade Stücke = Code, bleiben unformatiert
        for j, s in enumerate(stuecke):
            if j % 2:
                stuecke[j] = f"<code>{escape(s)}</code>"
                continue
            s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(s))
            stuecke[j] = re.sub(r"\[(\d+)\]", lambda m: f'<a class="beleg" href="#q{m[1]}">[{m[1]}]</a>'
                                if 1 <= int(m[1]) <= anzahl else m[0], s)
        for absatz in re.split(r"\n\s*\n", "".join(stuecke)):
            if absatz.strip():
                html.append("<p>" + absatz.strip().replace("\n", "<br>") + "</p>")
    return "".join(html)


MARKE = ' <span class="marke">in der Antwort genutzt</span>'


def antwort_html(r: dict, modus: str) -> str:
    genutzt = {(t.quelle, t.ueberschrift) for t in r["quellen"]}
    n = len(r["treffer"])
    stellen = "".join(
        f'<div id="q{i}" class="quelle{" genutzt" if (t.quelle, t.ueberschrift) in genutzt else ""}">'
        f"<b>[{i}] {escape(t.ueberschrift)}</b> <a class=\"leise\" href=\"/lerntexte/{quote(t.quelle)}\" target=\"_blank\">{escape(t.quelle)}</a>"
        f"{MARKE if (t.quelle, t.ueberschrift) in genutzt else ''}{formatieren(t.inhalt)}</div>"
        for i, t in enumerate(r["treffer"], 1))
    html = (f'<section class="antwort" aria-live="polite"><h2>{"Tipp" if modus == "B" else "Erklärung"}</h2>'
            f'{formatieren(r["antwort"], n)}</section>')
    if not n:
        return html
    if modus == "B":     # Die Textstellen enthalten die Lösung → erst auf Wunsch zeigen
        return html + ('<section class="quellen"><details><summary>Textstellen zum Nachlesen (enthalten die Lösung)</summary>'
                       f"{stellen}</details></section>")
    return html + f'<section class="quellen"><h2>{"Woher die Antwort stammt" if genutzt else "Durchsuchte Textstellen"}</h2>{stellen}</section>'


def fehler_html(meldung: str) -> str:
    return f'<section role="alert"><h2 class="fehlt">Das hat nicht geklappt</h2><p>{escape(meldung)}</p></section>'


def bereitschaft_html(ergebnis: list[tuple[bool, str]], download: dict | None = None) -> str:
    """Hinweiskasten, solange etwas fehlt, mit einem Knopf für den nächsten Schritt."""
    if all(ok for ok, _ in ergebnis):
        return ""
    d = download or {}
    if d.get("laeuft"):
        return ('<section class="laedt"><h2>Modelle werden geladen</h2><p id="stand">'
                f'{escape(d["modell"])}: {d["prozent"]} %</p><progress max="100" value="{d["prozent"]}"></progress>'
                '<p class="leise">Das passiert nur einmal. Du kannst die Seite offen lassen.</p></section>')
    punkte = "".join(f"<li>{'✓' if ok else '✗'} {escape(t)}</li>" for ok, t in ergebnis)
    knopf = ""
    if E.MODELL_API == "ollama" and ergebnis[0][0] and any(not ok and t.startswith("Modell ") for ok, t in ergebnis):
        knopf = ('<form method="post" action="/modelle-laden"><button class="haupt" data-warten="Startet …">'
                 "Modelle jetzt laden</button></form>")
    elif all(ok for ok, _ in ergebnis[:-1]) and "Lerntexte" in ergebnis[-1][1]:
        knopf = ('<form method="post" action="/einlesen"><button class="haupt" data-warten="Liest ein …">'
                 "Lerntexte jetzt einlesen</button></form>")
    fehler = f'<p class="fehlt">{escape(d["fehler"])}</p>' if d.get("fehler") else ""
    return f'<section><h2 class="fehlt">Noch nicht ganz bereit</h2><ul>{punkte}</ul>{fehler}{knopf}</section>'


def rahmen(titel: str, aktiv: str, inhalt: str) -> str:
    menue = "".join(f'<a href="{ziel}"{" aria-current=page" if ziel == aktiv else ""}>{name}</a>'
                    for ziel, name in (("/", "Fragen"), ("/lerntexte", "Lerntexte"), ("/einrichtung", "Einrichtung")))
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(titel)}</title><style>{STIL}</style></head><body>
<nav>{menue}</nav>{inhalt}
<script>{SKRIPT}</script></body></html>"""


def seite(modell: str, frage: str = "", modus: str = "A", ergebnis: str = "") -> str:
    a, b = ("", "checked") if modus == "B" else ("checked", "")
    beispiele = "" if frage else '<div class="beispiele">' + "".join(
        f'<button type="button" data-frage="{escape(f)}">{escape(f)}</button>' for f in BEISPIELE) + "</div>"
    return rahmen("Lernhelfer", "/", f"""<h1>Lernhelfer</h1>
<p class="leise">Antwortet nur aus deinen Lerntexten und zeigt die Quelle. Modell: {escape(modell)}</p>
<form method="post" action="/">
<textarea name="frage" required maxlength="1000" aria-label="Deine Frage" placeholder="Was möchtest du wissen?">{escape(frage)}</textarea>
<div class="zeile"><label><input type="radio" name="modus" value="A" {a}> Erklären</label>
<label><input type="radio" name="modus" value="B" {b}> Nur ein Tipp</label>
<button class="haupt" data-warten="Denkt nach …">Fragen</button></div></form>{beispiele}{ergebnis}""")


def lerntexte_seite(dateien: list[tuple[str, list[tuple[str, str]]]], eingelesen: int) -> str:
    im_ordner = sum(len(teile) for _, teile in dateien)
    zeilen = "".join(f'<li><a href="/lerntexte/{quote(name)}">{escape(name)}</a> '
                     f'<span class="leise">{escape(", ".join(u for u, _ in teile)) or "keine Abschnitte gefunden"}</span></li>'
                     for name, teile in dateien)
    stand = (f"Alle {im_ordner} Abschnitte sind eingelesen." if im_ordner == eingelesen else
             f"Im Ordner sind {im_ordner} Abschnitte, eingelesen sind {eingelesen}. Bitte neu einlesen.")
    return rahmen("Lerntexte", "/lerntexte", f"""<h1>Deine Lerntexte</h1>
<p class="leise">Neue Texte als Markdown-Datei in den Ordner „lerntexte“ legen und hier einlesen. Nach Änderungen an einem Text ebenso.
<a href="/einrichtung#lerntexte">Welche Texte sich eignen und was bei fremden Texten gilt</a></p>
<section><p id="abgleich">{stand}</p><form method="post" action="/einlesen">
<div><button class="haupt" data-warten="Liest ein …">Neu einlesen</button></div></form></section>
<section><h2>{len(dateien)} Dateien</h2><ul>{zeilen}</ul></section>""")


def lerntext_seite(name: str, text: str) -> str:
    return rahmen(name, "", f'<h1>{escape(name)}</h1><p class="leise">So sieht ein Lerntext aus: eine Überschrift mit #, '
                            f'Abschnitte mit ##.</p><pre class="roh">{escape(text)}</pre>')
