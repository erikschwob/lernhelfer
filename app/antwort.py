"""Antwortweg: erst Textstellen suchen, dann das Modell NUR daraus antworten lassen.

Modus A „Erklären“: beantwortet die Frage, nennt die Quelle.
Modus B „Tipp“:     sokratisch – gibt einen Denkanstoß, verrät aber NICHT die Lösung.
"""
import re

from . import ollama
from .suche import Treffer, suchen

GRUND = ("Du bist ein Lernhelfer für Auszubildende (Fachinformatik). Antworte auf Deutsch, kurz und freundlich. "
         "Nutze AUSSCHLIESSLICH die nummerierten Textstellen unten. Steht die Antwort nicht darin, sage genau: "
         "„Dazu steht nichts in meinen Lerntexten.“ Nenne am Ende die genutzte Quelle als [Nummer].")

MODUS = {
    "A": "Erkläre die Antwort verständlich, gern mit einem kurzen Beispiel aus den Textstellen.",
    "B": ("Verrate die Lösung NICHT – kein fertiger Code, kein Ergebnis. Gib höchstens zwei Denkanstöße oder "
          "eine Rückfrage, die zur Lösung führt, und verweise auf die passende Textstelle."),
}


def system_prompt(modus: str, treffer: list[Treffer]) -> str:
    stellen = "\n\n".join(f"[{n}] {t.ueberschrift} ({t.quelle})\n{t.inhalt}" for n, t in enumerate(treffer, 1))
    return f"{GRUND}\n{MODUS[modus]}\n\nTextstellen:\n{stellen}"


def quellen_im_text(text: str, treffer: list[Treffer]) -> list[Treffer]:
    """Welche Textstellen nennt die Antwort als [n]? (für die Anzeige und die Messung)"""
    nummern = {int(n) for n in re.findall(r"\[(\d+)\]", text)}
    return [t for n, t in enumerate(treffer, 1) if n in nummern]


def antworten(frage: str, modus: str = "A", art: str = "beides", modell: str | None = None,
              suche=suchen, chat=ollama.chat) -> dict:
    treffer = suche(frage, art)
    if not treffer:
        return {"antwort": "Dazu steht nichts in meinen Lerntexten.", "quellen": [], "treffer": []}
    text = chat(system_prompt(modus, treffer), frage, modell)
    return {"antwort": text, "quellen": quellen_im_text(text, treffer), "treffer": treffer}
