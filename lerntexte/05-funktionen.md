# Funktionen

## Definieren und aufrufen
```python
def brutto(netto, steuersatz=0.19):
    return netto * (1 + steuersatz)
```
`def` definiert die Funktion, `return` gibt das Ergebnis zurück. Ohne `return` gibt eine Funktion `None` zurück. Aufruf: `brutto(100)` oder `brutto(100, 0.07)`.

## Parameter
Parameter mit Standardwert (`steuersatz=0.19`) sind optional und müssen hinter den Pflichtparametern stehen. Beim Aufruf kann man Namen nennen: `brutto(netto=100, steuersatz=0.07)` – das macht Code lesbarer.

## Gültigkeitsbereich
Variablen, die in einer Funktion angelegt werden, sind lokal: Außerhalb der Funktion gibt es sie nicht. Eine Funktion sollte ihre Werte über Parameter bekommen und über `return` zurückgeben, statt globale Variablen zu ändern.

## Warum Funktionen?
Sie vermeiden doppelten Code, geben einem Schritt einen sprechenden Namen und lassen sich einzeln testen.
