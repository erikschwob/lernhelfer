# Verzweigungen mit if, elif und else

## Grundform
```python
if note <= 2:
    print("gut")
elif note <= 4:
    print("bestanden")
else:
    print("nicht bestanden")
```
Python prüft von oben nach unten und führt nur den ERSTEN zutreffenden Block aus. Die Einrückung (4 Leerzeichen) gehört zur Syntax.

## Vergleichs- und Logikoperatoren
Vergleiche: `==` gleich, `!=` ungleich, `<`, `<=`, `>`, `>=`. Ein einzelnes `=` ist eine Zuweisung, kein Vergleich. Verknüpfen mit `and`, `or`, `not`. Bereiche lassen sich verketten: `0 <= x < 10`.

## Wahrheitswert von Werten
Leere Werte gelten als falsch: `0`, `""`, `[]`, `{}` und `None`. Deshalb funktioniert `if liste:` als Prüfung „ist die Liste nicht leer?“.
