"""Web-App: eine Seite mit Frage, Modus-Wahl und Antwort samt Quellen."""
import logging
import threading
from pathlib import Path

import psycopg
from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import einstellungen as E
from . import modell
from .antwort import antworten
from .einlesen import einlesen, zerlegen
from .modell import ModellFehler
from .pruefen import anzahl_abschnitte, fehlende_modelle, pruefen
from .seite import antwort_html, bereitschaft_html, fehler_html, lerntext_seite, lerntexte_seite, seite

app = FastAPI(title="Lernhelfer", docs_url=None, redoc_url=None, openapi_url=None)
log = logging.getLogger("uvicorn.error")
EINRICHTUNG = Path(__file__).resolve().parent.parent / "START-HIER.html"
einlesen_sperre = threading.Lock()
download = {"laeuft": False, "modell": "", "prozent": 0, "fehler": ""}
download_sperre = threading.Lock()


def _eigene_herkunft(request: Request) -> bool:
    """Neuere Browser schicken Sec-Fetch-Site, ältere nur Origin. Fehlt beides, war es kein Browser (z. B. curl)."""
    herkunft = request.headers.get("sec-fetch-site")
    if herkunft:
        return herkunft in ("same-origin", "none")
    origin = request.headers.get("origin")
    return origin is None or origin.split("://", 1)[-1] == request.headers.get("host")


@app.middleware("http")
async def nur_eigene_seite(request: Request, weiter):
    """Es gibt keine Anmeldung: Andere Webseiten im selben Browser dürfen hier nichts auslösen."""
    if request.method == "POST" and not _eigene_herkunft(request):
        return HTMLResponse("Anfrage von einer fremden Seite abgelehnt.", status_code=403)
    return await weiter(request)


# Zuletzt hinzugefügt = läuft zuerst. Schützt vor DNS-Rebinding: Eine fremde Adresse, die auf 127.0.0.1 zeigt, wird abgelehnt.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=E.ERLAUBTE_HOSTS, www_redirect=False)


def meldung(e: Exception) -> str:
    """Verständlicher Text für die Seite; Einzelheiten stehen nur im Protokoll."""
    log.warning("Anfrage fehlgeschlagen: %s", type(e).__name__, exc_info=e)
    if isinstance(e, (ModellFehler, ValueError)):
        return str(e)
    if isinstance(e, psycopg.errors.DataException):
        return "Das Embedding-Modell wurde gewechselt. Bitte die Lerntexte neu einlesen."
    return "Die Datenbank ist nicht erreichbar oder nicht eingerichtet."


@app.get("/", response_class=HTMLResponse)
def start():
    return seite(E.MODELL, ergebnis=bereitschaft_html(pruefen(), download))


@app.post("/", response_class=HTMLResponse)
def fragen(frage: str = Form(...), modus: str = Form("A")):
    modus = "B" if modus == "B" else "A"
    frage = frage.strip()[:1000]
    try:
        html = antwort_html(antworten(frage, modus), modus)
    except (ModellFehler, psycopg.Error) as e:
        html = fehler_html(meldung(e))
    return seite(E.MODELL, frage, modus, html)


@app.post("/einlesen")
def lerntexte_einlesen():
    try:
        with einlesen_sperre:
            einlesen()
    except (ModellFehler, ValueError, psycopg.Error) as e:
        return HTMLResponse(seite(E.MODELL, ergebnis=fehler_html(meldung(e))))
    return RedirectResponse("/lerntexte", status_code=303)


def _dateien() -> dict[str, Path]:
    return {p.name: p for p in sorted(Path(E.LERNTEXTE).glob("*.md"))}


@app.get("/lerntexte", response_class=HTMLResponse)
def lerntexte():
    dateien = [(name, zerlegen(p.read_text(encoding="utf-8"), name)) for name, p in _dateien().items()]
    try:
        eingelesen = anzahl_abschnitte()
    except psycopg.Error:
        eingelesen = 0
    return lerntexte_seite(dateien, eingelesen)


@app.get("/lerntexte/{name}", response_class=HTMLResponse)
def lerntext(name: str):
    pfad = _dateien().get(name)      # nur Namen aus dem Ordner, kein frei wählbarer Pfad
    if not pfad:
        raise HTTPException(404, "Diesen Lerntext gibt es nicht.")
    return lerntext_seite(name, pfad.read_text(encoding="utf-8"))


@app.get("/einrichtung")
def einrichtung():
    return FileResponse(EINRICHTUNG, media_type="text/html")


def _modelle_laden(namen: list[str]):
    try:
        for name in namen:
            download.update(modell=name, prozent=0)
            modell.laden(name, lambda p: download.update(prozent=p))
    except ModellFehler as e:
        download["fehler"] = str(e)
    finally:
        download["laeuft"] = False


@app.post("/modelle-laden")
def modelle_laden():
    """Lädt nur die beiden Modelle, die in .env stehen."""
    with download_sperre:
        if not download["laeuft"] and E.MODELL_API == "ollama" and (namen := fehlende_modelle()):
            download.update(laeuft=True, modell=namen[0], prozent=0, fehler="")
            threading.Thread(target=_modelle_laden, args=(namen,), daemon=True).start()
    return RedirectResponse("/", status_code=303)


@app.get("/fortschritt")
def fortschritt():
    return download


@app.get("/gesund")
def gesund():
    return {"ok": True}
