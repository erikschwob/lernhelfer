# Klassen und Objekte

## Klasse und Objekt
Eine Klasse ist ein Bauplan, ein Objekt ein danach gebautes Exemplar.
```python
class Konto:
    def __init__(self, inhaber, stand=0):
        self.inhaber = inhaber
        self.stand = stand

    def einzahlen(self, betrag):
        if betrag <= 0:
            raise ValueError("Betrag muss positiv sein")
        self.stand += betrag
```
`k = Konto("Ada")` erzeugt ein Objekt; `__init__` ist der Konstruktor und setzt die Startwerte.

## self
`self` ist das Objekt selbst. Über `self.stand` greift eine Methode auf die Attribute genau dieses Objekts zu. Beim Aufruf `k.einzahlen(50)` setzt Python `self` automatisch.

## Kapselung
Die Methode `einzahlen` prüft den Betrag, bevor sie den Stand ändert. So bleibt das Objekt immer gültig. Das ist der Kern der Kapselung: Daten nur über Methoden ändern, die Regeln einhalten.

## Vererbung
`class Sparkonto(Konto):` übernimmt alles von `Konto` und kann Methoden ergänzen oder überschreiben. `super().__init__(...)` ruft den Konstruktor der Elternklasse auf.
