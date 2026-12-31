"""Antwortweg: erst Textstellen suchen, dann das Modell NUR daraus antworten lassen.

Modus A „Erklären“: beantwortet die Frage, nennt die Quelle.
Modus B „Tipp“:     sokratisch – gibt einen Denkanstoß, verrät aber NICHT die Lösung.
"""
import re

from . import modell as sprachmodell
from .suche import Treffer, suchen

ERKLAEREN = (
    "Du bist ein Lernhelfer für Auszubildende (Fachinformatik). Antworte auf Deutsch, kurz und freundlich. "
    "Nutze AUSSCHLIESSLICH die nummerierten Textstellen unten. Steht die Antwort nicht darin, sage genau: "
    "„Dazu steht nichts in meinen Lerntexten.“ Nenne am Ende die genutzte Quelle als [Nummer].\n"
    "Erkläre die Antwort verständlich, gern mit einem kurzen Beispiel aus den Textstellen.")

# Eigene Anweisung statt eines Zusatzes: Kleine Modelle folgen sonst dem „Antworte“ und verraten die Lösung.
TIPP = (
    "Du bist ein geduldiger Lernbegleiter für Auszubildende (Fachinformatik). Du beantwortest Fragen NICHT, "
    "sondern hilfst der Person, selbst darauf zu kommen. Verrate die Lösung NICHT: Nenne weder das Ergebnis noch den "
    "gesuchten Befehl, Wert oder Code und zitiere die Textstellen nicht. Schreibe auf Deutsch genau eine Rückfrage, "
    "die zum Nachdenken anregt, und sage dann, in welcher Textstelle [Nummer] die Person nachlesen kann.\n"
    "Beispiel. Frage: „Womit beende ich eine Schleife vorzeitig?“ Gute Hilfe: „Was müsste passieren, sobald du "
    "gefunden hast, was du suchst? Lies dazu Textstelle [2].“ Schlechte Hilfe, weil sie die Lösung nennt: „Mit break.“")

TIPP_ERINNERUNG = "\n\n(Bitte nicht beantworten. Nur eine Rückfrage und die Nummer der Textstelle zum Nachlesen.)"

LEER = "Das Modell hat keine Antwort geliefert. Bitte noch einmal fragen."


def system_prompt(modus: str, treffer: list[Treffer]) -> str:
    stellen = "\n\n".join(f"[{n}] {t.ueberschrift} ({t.quelle})\n{t.inhalt}" for n, t in enumerate(treffer, 1))
    return f"{TIPP if modus == 'B' else ERKLAEREN}\n\nTextstellen:\n{stellen}"


def quellen_im_text(text: str, treffer: list[Treffer]) -> list[Treffer]:
    """Welche Textstellen nennt die Antwort als [n]? (für die Anzeige und die Messung)"""
    nummern = {int(n) for n in re.findall(r"\[(\d+)\]", text)}
    return [t for n, t in enumerate(treffer, 1) if n in nummern]


def antworten(frage: str, modus: str = "A", art: str = "beides", modell: str | None = None,
              suche=suchen, chat=sprachmodell.chat) -> dict:
    treffer = suche(frage, art)
    if not treffer:
        return {"antwort": "Dazu steht nichts in meinen Lerntexten.", "quellen": [], "treffer": []}
    text = chat(system_prompt(modus, treffer), frage + (TIPP_ERINNERUNG if modus == "B" else ""), modell)
    if not text.strip():
        text = LEER
    return {"antwort": text, "quellen": quellen_im_text(text, treffer), "treffer": treffer}
