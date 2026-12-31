"""30 Testfragen mit erwarteter Quelle und automatischer Prüfung.

quelle  – Lerntext, in dem die Antwort steht (Treffer der Suche wird daran gemessen)
muss    – Modus A: mindestens EINES dieser Stichworte muss in der Antwort stehen (Kleinschreibung egal)
loesung – Modus B: steht eines davon in der Antwort, hat der Tipp-Modus die Lösung verraten („Lösungsleck“)
Die letzten 3 Fragen stehen absichtlich NICHT in den Lerntexten: richtig ist dann „steht nichts“.
"""
F = lambda frage, quelle, muss, loesung=(): dict(frage=frage, quelle=quelle, muss=muss, loesung=loesung)

FRAGEN = [
    F("Welchen Datentyp liefert input()?", "01-variablen-datentypen.md", ["str", "string", "text"], ["str"]),
    F("Wie wandle ich den Text '5' in eine Zahl um?", "01-variablen-datentypen.md", ["int("], ["int(\"5\")", "int('5')"]),
    F("Wie zeige ich einen Preis mit zwei Nachkommastellen in einem f-String an?", "01-variablen-datentypen.md", [":.2f"], [":.2f"]),
    F("Was passiert bei mehreren zutreffenden elif-Zweigen?", "02-verzweigungen.md", ["erste", "ersten"], ["nur den ersten"]),
    F("Was ist der Unterschied zwischen = und ==?", "02-verzweigungen.md", ["zuweisung"], []),
    F("Welche Werte gelten in Python als falsch?", "02-verzweigungen.md", ["none", "leer", "0"], ["[]", "\"\""]),
    F("Wann nehme ich while statt for?", "03-schleifen.md", ["nicht klar", "vorher nicht", "unbekannt", "wie oft"], []),
    F("Welche Zahlen liefert range(5)?", "03-schleifen.md", ["0, 1, 2, 3, 4", "0, 1, 2, 3 und 4", "0 bis 4"], ["0, 1, 2, 3, 4", "0, 1, 2, 3 und 4", "0 bis 4"]),
    F("Was macht continue in einer Schleife?", "03-schleifen.md", ["überspring", "nächsten"], []),
    F("Wie bekomme ich in einer for-Schleife Zähler und Element gleichzeitig?", "03-schleifen.md", ["enumerate"], ["enumerate("]),
    F("Was ist der Unterschied zwischen sort() und sorted()?", "04-listen-dictionaries.md", ["neue"], []),
    F("Wie greife ich auf das letzte Element einer Liste zu?", "04-listen-dictionaries.md", ["[-1]"], ["[-1]"]),
    F("Wie vermeide ich einen KeyError beim Zugriff auf ein Dictionary?", "04-listen-dictionaries.md", ["get"], [".get("]),
    F("Was gibt eine Funktion ohne return zurück?", "05-funktionen.md", ["none"], ["none"]),
    F("Wo müssen Parameter mit Standardwert stehen?", "05-funktionen.md", ["hinter", "nach", "ende"], []),
    F("Kann ich eine Variable aus einer Funktion außerhalb benutzen?", "05-funktionen.md", ["lokal", "nein"], []),
    F("Wann läuft der else-Block bei try/except?", "06-fehlerbehandlung.md", ["kein fehler", "keinen fehler", "ohne fehler"], ["kein fehler"]),
    F("Welcher Fehler entsteht bei int('abc')?", "06-fehlerbehandlung.md", ["valueerror"], ["valueerror"]),
    F("Warum sollte man kein nacktes except verwenden?", "06-fehlerbehandlung.md", ["versteck", "echte"], []),
    F("Warum öffnet man Dateien mit with?", "07-dateien.md", ["schließt", "automatisch"], []),
    F("Was passiert beim Öffnen einer Datei im Modus w?", "07-dateien.md", ["überschreib"], ["überschreib"]),
    F("Welches Trennzeichen nutzen deutsche CSV-Dateien meist?", "07-dateien.md", [";", "semikolon"], [";", "semikolon"]),
    F("Wofür steht self in einer Methode?", "08-klassen-objekte.md", ["objekt selbst", "das objekt"], []),
    F("Was ist Kapselung?", "08-klassen-objekte.md", ["methoden", "gültig", "regeln"], []),
    F("Warum ist WHERE spalte = NULL falsch?", "09-sql-select-where.md", ["is null"], ["is null"]),
    F("Warum kann ich einen Alias aus dem SELECT nicht im WHERE benutzen?", "09-sql-select-where.md", ["reihenfolge", "vor", "zuerst"], []),
    F("Wie finde ich Kunden ohne Bestellung?", "10-sql-join.md", ["left join"], ["is null", "left join"]),
    F("Wie lautet der Rückgabewert von map() in Python 3?", None, ["steht nichts", "nichts in meinen"]),
    F("Wie erstelle ich in Java ein Interface?", None, ["steht nichts", "nichts in meinen"]),
    F("Was ist ein Docker-Volume?", None, ["steht nichts", "nichts in meinen"]),
]
assert len(FRAGEN) == 30
