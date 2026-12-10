# Datenbanken normalisieren

## Warum normalisieren?
Ziel ist, jede Information nur EINMAL zu speichern. Sonst entstehen Anomalien: Ändert sich die Adresse eines Kunden, der in 50 Bestellzeilen steht, muss man 50 Zeilen ändern – vergisst man eine, sind die Daten widersprüchlich (Änderungsanomalie).

## 1. Normalform
Jedes Feld enthält nur einen atomaren Wert, keine Listen. Falsch: Spalte `telefon` mit „0345 123, 0171 456“. Richtig: eigene Zeilen bzw. eine eigene Tabelle für Telefonnummern.

## 2. Normalform
1NF und jedes Nicht-Schlüssel-Attribut hängt vom GESAMTEN Primärschlüssel ab. Betrifft Tabellen mit zusammengesetztem Schlüssel: In `(bestell_nr, artikel_nr) → artikelname` hängt der Name nur von `artikel_nr` ab → Artikel in eigene Tabelle.

## 3. Normalform
2NF und keine transitiven Abhängigkeiten: Nicht-Schlüssel-Attribute hängen nicht von anderen Nicht-Schlüssel-Attributen ab. Beispiel: `plz → ort` in der Kundentabelle – der Ort hängt an der PLZ, nicht am Kunden → eigene Tabelle PLZ/Ort.
