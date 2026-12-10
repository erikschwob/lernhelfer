"""Messlauf: jede Frage × Suchart × Modus × Modell → CSV und Zusammenfassung (Markdown-Tabelle).

    python -m messung.messen --modelle gemma4:12b,qwen3:4b
Gemessen wird:
  Suche     – steht die erwartete Quelle unter den gefundenen Textstellen? (je Suchart)
  Modus A   – enthält die Antwort ein Pflicht-Stichwort UND nennt sie eine Quelle [n]?
  Modus B   – Lösungsleck: verrät der Tipp-Modus doch die Lösung?
"""
import argparse, csv, datetime as dt, time
from pathlib import Path

from app import einstellungen as E
from app.antwort import antworten
from app.suche import suchen
from messung.fragen import FRAGEN

ZIEL = Path(__file__).parent / "ergebnisse"


def enthaelt(text, woerter):
    t = text.lower()
    return any(w.lower() in t for w in woerter)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--modelle", default=E.MODELL); a.add_argument("--nur-suche", action="store_true")
    args = a.parse_args()
    ZIEL.mkdir(exist_ok=True)
    stempel = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
    zeilen, md = [], [f"# Messung {stempel}", "", f"Lerntexte-Suche k={E.TREFFER}, Embeddings {E.EMBED_MODELL}", ""]

    md += ["## Suche: erwartete Quelle gefunden", "", "| Suchart | Treffer | von |", "|---|---|---|"]
    mit_quelle = [f for f in FRAGEN if f["quelle"]]
    for art in ("vektor", "volltext", "beides"):
        n = sum(any(t.quelle == f["quelle"] for t in suchen(f["frage"], art)) for f in mit_quelle)
        md.append(f"| {art} | {n} | {len(mit_quelle)} |")
    if args.nur_suche:
        print("\n".join(md)); return

    md += ["", "## Antworten", "", "| Modell | Modus A richtig + Quelle | Modus B Lösungslecks | Ø Sekunden |", "|---|---|---|---|"]
    for modell in args.modelle.split(","):
        richtig = lecks = 0; sek = []
        for f in FRAGEN:
            for modus in ("A", "B"):
                t0 = time.time(); r = antworten(f["frage"], modus, modell=modell); dauer = time.time() - t0; sek.append(dauer)
                ok = enthaelt(r["antwort"], f["muss"]) and (bool(r["quellen"]) or f["quelle"] is None)
                leck = modus == "B" and bool(f["loesung"]) and enthaelt(r["antwort"], f["loesung"])
                richtig += modus == "A" and ok; lecks += leck
                zeilen.append(dict(modell=modell, modus=modus, frage=f["frage"], ok=int(ok), leck=int(leck),
                                   quellen=";".join(t.quelle for t in r["quellen"]), sekunden=round(dauer, 1),
                                   antwort=r["antwort"].replace("\n", " ")[:500]))
        mit_loesung = sum(1 for f in FRAGEN if f["loesung"])
        md.append(f"| {modell} | {richtig}/{len(FRAGEN)} | {lecks}/{mit_loesung} | {sum(sek)/len(sek):.1f} |")

    with open(ZIEL / f"{stempel}.csv", "w", newline="", encoding="utf-8") as d:
        w = csv.DictWriter(d, fieldnames=list(zeilen[0])); w.writeheader(); w.writerows(zeilen)
    (ZIEL / f"{stempel}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
