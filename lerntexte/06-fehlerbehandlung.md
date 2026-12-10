# Fehlerbehandlung mit try und except

## Grundform
```python
try:
    zahl = int(input("Zahl: "))
except ValueError:
    print("Das war keine Zahl.")
else:
    print("Danke!")
finally:
    print("Ende")
```
Der `try`-Block wird versucht. Tritt der genannte Fehler auf, springt Python in `except`. `else` läuft nur, wenn KEIN Fehler auftrat, `finally` läuft immer – gut zum Aufräumen.

## Häufige Fehlertypen
`ValueError` (falscher Wert, z. B. `int("x")`), `ZeroDivisionError` (Division durch 0), `KeyError` (Schlüssel fehlt im Dictionary), `IndexError` (Index außerhalb der Liste), `FileNotFoundError` (Datei fehlt), `TypeError` (falscher Typ, z. B. `"3" + 4`).

## Gute Praxis
Nur die Fehler abfangen, die man erwartet und sinnvoll behandeln kann. Ein nacktes `except:` versteckt echte Programmierfehler. Eigene Fehler löst man mit `raise ValueError("Begründung")` aus.
