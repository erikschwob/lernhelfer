# Variablen und Datentypen in Python

## Was ist eine Variable?
Eine Variable ist ein Name für einen Wert. Mit `=` wird zugewiesen: `alter = 17`. Python legt den Typ selbst fest (dynamische Typisierung). Ein Name kann später einen Wert eines anderen Typs bekommen, guter Stil ist das aber nicht.

## Die wichtigsten Datentypen
- `int` ganze Zahlen: `42`
- `float` Kommazahlen mit Punkt: `3.14`
- `str` Text in Anführungszeichen: `"Hallo"`
- `bool` Wahrheitswerte: `True` oder `False`
- `None` bedeutet „kein Wert“.
Mit `type(x)` sieht man den Typ eines Werts.

## Typumwandlung
`input()` liefert immer einen `str`. Zum Rechnen muss man umwandeln: `int("5")` ergibt `5`, `float("2.5")` ergibt `2.5`, `str(7)` ergibt `"7"`. `int("abc")` löst einen `ValueError` aus.

## f-Strings
Werte in Text einsetzen: `f"Du bist {alter} Jahre alt"`. Mit `{preis:.2f}` werden zwei Nachkommastellen angezeigt.
