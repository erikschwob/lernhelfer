"""Lerntexte einlesen: Markdown-Datei → Abschnitte (an „## “-Überschriften) → Vektor → Datenbank.

Aufruf:  python -m app.einlesen            (liest alle *.md aus LERNTEXTE neu ein)
"""
import re
from pathlib import Path

import psycopg

from . import einstellungen as E
from . import modell


def zerlegen(text: str, quelle: str) -> list[tuple[str, str]]:
    """Teilt einen Lerntext an jeder „## “-Überschrift. Ergebnis: [(Überschrift, Inhalt), …].
    Text vor der ersten ##-Überschrift bekommt den Titel der Datei (# …) als Überschrift."""
    titel = re.search(r"^# (.+)$", text, re.M)
    teile = re.split(r"^## (.+)$", text, flags=re.M)
    abschnitte = []
    vorspann = re.sub(r"^# .+$", "", teile[0], flags=re.M).strip()
    if vorspann:
        abschnitte.append((titel.group(1).strip() if titel else quelle, vorspann))
    for ueberschrift, inhalt in zip(teile[1::2], teile[2::2]):
        if inhalt.strip():
            abschnitte.append((ueberschrift.strip(), inhalt.strip()))
    return abschnitte


def einlesen(ordner: str = E.LERNTEXTE, embed=modell.embed) -> int:
    alle = []
    for datei in sorted(Path(ordner).glob("*.md")):
        alle += [(datei.name, u, i) for u, i in zerlegen(datei.read_text(encoding="utf-8"), datei.name)]
    if not alle:
        raise ValueError(f"Keine Lerntexte (*.md mit „## “-Abschnitten) in {ordner} gefunden")
    # Überschrift mit einbetten: „Schleifen: for läuft über …“ findet man besser als nur den Inhalt.
    vektoren = embed([f"{u}: {i}" for _, u, i in alle])
    with psycopg.connect(E.DATENBANK_URL) as db:
        db.execute("TRUNCATE abschnitt RESTART IDENTITY")
        # Jedes Embedding-Modell hat eine eigene Vektorlänge (bge-m3: 1024) → Spalte passend einstellen.
        db.execute(f"ALTER TABLE abschnitt ALTER COLUMN embedding TYPE vector({len(vektoren[0])})")
        for (quelle, u, i), v in zip(alle, vektoren):
            db.execute("INSERT INTO abschnitt (quelle, ueberschrift, inhalt, embedding) VALUES (%s, %s, %s, %s::vector)",
                       (quelle, u, i, str(v)))
    return len(alle)


if __name__ == "__main__":
    print(f"{einlesen()} Abschnitte eingelesen")
