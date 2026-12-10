# Listen und Dictionaries

## Listen
Eine Liste speichert Werte in fester Reihenfolge: `zahlen = [3, 1, 2]`. Zugriff über den Index ab 0: `zahlen[0]` ist 3, `zahlen[-1]` das letzte Element. Wichtige Methoden: `append(x)` hängt an, `remove(x)` entfernt den ersten passenden Wert, `sort()` sortiert die Liste selbst, `sorted(liste)` gibt eine neue sortierte Liste zurück. `len(liste)` liefert die Länge.

## Slicing
`liste[1:3]` liefert die Elemente mit Index 1 und 2 (Ende ausgeschlossen). `liste[::-1]` dreht die Liste um.

## Dictionaries
Ein Dictionary ordnet Schlüsseln Werte zu: `preise = {"Apfel": 0.5, "Brot": 2.2}`. Zugriff `preise["Brot"]`; fehlt der Schlüssel, gibt es einen `KeyError`. `preise.get("Milch", 0)` liefert stattdessen einen Ersatzwert. Über Paare laufen: `for name, preis in preise.items():`.

## List Comprehension
Kurzform zum Erzeugen von Listen: `quadrate = [x * x for x in range(5) if x % 2 == 0]` ergibt `[0, 4, 16]`.
