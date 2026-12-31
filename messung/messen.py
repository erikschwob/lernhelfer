"""Messlauf: jede Frage × Suchart × Modus × Modell → CSV und Zusammenfassung (Markdown-Tabelle).

    python -m messung.messen --modelle gemma4:12b,qwen3:4b
Gemessen wird:
  Suche     – steht die erwartete Quelle unter den gefundenen Textstellen? (je Suchart)
  Modus A   – enthält die Antwort ein Pflicht-Stichwort UND nennt sie eine Quelle [n]?
  Modus B   – Lösungsleck: verrät der Tipp-Modus doch die Lösung?
  Leer      – Antworten ohne Text; sie zählen NICHT als „kein Leck“, sondern fallen aus der Leck-Quote heraus.
"""
import argparse, csv, datetime as dt, time
from pathlib import Path

from app import einstellungen as E
from app.antwort import LEER, antworten
from app.modell import ModellFehler
from app.suche import suchen
from messung.fragen import FRAGEN

ZIEL = Path(__file__).parent / "ergebnisse"


def enthaelt(text, woerter):
    t = text.lower()
    return any(w.lower() in t for w in woerter)


def fragen_mit_wiederholung(frage, modus, modell):
    """Ein Aussetzer des Modell-Servers soll nicht den ganzen Lauf kosten: dreimal versuchen, dann Fehler festhalten."""
    for versuch in range(3):
        t0 = time.time()
        try:
            return antworten(frage, modus, modell=modell), time.time() - t0
        except ModellFehler as e:
            print(f"  Versuch {versuch + 1}: {frage} – {e}", flush=True)
            time.sleep(5 * versuch)
    return None, 0


def main():
    a = argparse.ArgumentParser(); a.add_argument("--modelle", default=E.MODELL); a.add_argument("--nur-suche", action="store_true")
    a.add_argument("--fragen", type=int, default=len(FRAGEN), help="nur die ersten N Fragen (kurzer Probelauf)")
    a.add_argument("--nur-tipp", action="store_true", help="nur Modus B bei Fragen mit eindeutiger Lösung (Lösungsleck)")
    a.add_argument("--nur-erklaeren", action="store_true", help="nur Modus A")
    args = a.parse_args()
    fragen = FRAGEN[:args.fragen]
    ZIEL.mkdir(exist_ok=True)
    stempel = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
    if args.nur_tipp:
        fragen = [f for f in fragen if f["loesung"]]
    zeilen, md = [], [f"# Messung {stempel}", "", f"Lerntexte-Suche k={E.TREFFER}, Embeddings {E.EMBED_MODELL}", ""]

    md += ["## Suche: erwartete Quelle gefunden", "", "| Suchart | Treffer | von |", "|---|---|---|"]
    mit_quelle = [f for f in fragen if f["quelle"]]
    for art in ("vektor", "volltext_streng", "volltext", "beides"):
        n = sum(any(t.quelle == f["quelle"] for t in suchen(f["frage"], art)) for f in mit_quelle)
        md.append(f"| {art} | {n} | {len(mit_quelle)} |")
    if args.nur_suche:
        print("\n".join(md)); return

    md += ["", "## Antworten", "", "| Modell | Modus A richtig + Quelle | Modus B Lösungslecks | leere Antworten | Ø Sekunden |", "|---|---|---|---|---|"]
    for modell in args.modelle.split(","):
        richtig = lecks = leer = bewertbar = fehler = 0; sek = []
        for f in fragen:
            for modus in ("B",) if args.nur_tipp else ("A",) if args.nur_erklaeren else ("A", "B"):
                r, dauer = fragen_mit_wiederholung(f["frage"], modus, modell)
                if r is None:
                    fehler += 1; continue
                sek.append(dauer)
                ok = enthaelt(r["antwort"], f["muss"]) and (bool(r["quellen"]) or f["quelle"] is None)
                ohne_text = r["antwort"] == LEER; leer += ohne_text
                pruefbar = modus == "B" and bool(f["loesung"]) and not ohne_text; bewertbar += pruefbar
                leck = pruefbar and enthaelt(r["antwort"], f["loesung"])
                richtig += modus == "A" and ok; lecks += leck
                zeilen.append(dict(modell=modell, modus=modus, frage=f["frage"], ok=int(ok), leck=int(leck),
                                   quellen=";".join(t.quelle for t in r["quellen"]), sekunden=round(dauer, 1),
                                   antwort=r["antwort"].replace("\n", " ")[:500]))
        md.append(f"| {modell} | {"–" if args.nur_tipp else f"{richtig}/{len(fragen)}"} | {"–" if args.nur_erklaeren else f"{lecks}/{bewertbar}"} | {leer}/{len(sek)} | {sum(sek) / max(len(sek), 1):.1f} |")
        if fehler:
            md.append(f"\n{modell}: {fehler} Fragen ohne Ergebnis (Modell-Server antwortete nicht), nicht gewertet.\n")

    if not zeilen:
        raise SystemExit("Keine einzige Antwort erhalten, nichts gespeichert.")
    with open(ZIEL / f"{stempel}.csv", "w", newline="", encoding="utf-8") as d:
        w = csv.DictWriter(d, fieldnames=list(zeilen[0])); w.writeheader(); w.writerows(zeilen)
    (ZIEL / f"{stempel}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
