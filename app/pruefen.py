"""Prüft, ob alles bereit ist:  python -m app.pruefen   (Ende mit Fehlercode 1, wenn etwas fehlt)

Dieselbe Prüfung zeigt die Webseite an, solange etwas fehlt.
"""
import psycopg

from . import einstellungen as E
from . import modell


def anzahl_abschnitte() -> int:
    with psycopg.connect(E.DATENBANK_URL, connect_timeout=5) as db:
        return db.execute("SELECT count(*) FROM abschnitt").fetchone()[0]


def fehlende_modelle() -> list[str]:
    try:
        liste = modell.modelle()
    except modell.ModellFehler:
        return []
    return [n for n in (E.MODELL, E.EMBED_MODELL) if not modell.vorhanden(n, liste)]


def pruefen(modelle=modell.modelle, anzahl=anzahl_abschnitte) -> list[tuple[bool, str]]:
    """Liste aus (in Ordnung?, Meldung)."""
    ergebnis = []
    try:
        liste = modelle()
        ergebnis.append((True, "Modell-Server erreichbar"))
        for name in (E.MODELL, E.EMBED_MODELL):
            da = modell.vorhanden(name, liste)
            hilfe = " noch" if E.MODELL_API == "ollama" else " – im Modell-Server laden"      # Ollama: Knopf auf der Startseite
            ergebnis.append((da, f"Modell {name} vorhanden" if da else f"Modell {name} fehlt{hilfe}"))
    except modell.ModellFehler as e:
        ergebnis.append((False, str(e)))
    try:
        n = anzahl()
        ergebnis.append((n > 0, f"{n} Abschnitte eingelesen" if n else "Noch keine Lerntexte eingelesen"))
    except psycopg.Error:
        ergebnis.append((False, "Datenbank nicht erreichbar"))
    return ergebnis


if __name__ == "__main__":
    r = pruefen()
    print("\n".join(("✓ " if ok else "✗ ") + text for ok, text in r))
    raise SystemExit(0 if all(ok for ok, _ in r) else 1)
