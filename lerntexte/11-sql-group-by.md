# SQL: Gruppieren und Aggregatfunktionen

## Aggregatfunktionen
`COUNT(*)` zählt Zeilen, `SUM(spalte)` summiert, `AVG` bildet den Durchschnitt, `MIN` und `MAX` liefern Extremwerte. `COUNT(spalte)` zählt nur Zeilen, in denen die Spalte nicht NULL ist.

## GROUP BY
```sql
SELECT abteilung, COUNT(*) AS anzahl, AVG(gehalt) AS schnitt
FROM mitarbeiter GROUP BY abteilung;
```
Für jede Abteilung entsteht eine Ergebniszeile. Jede Spalte im SELECT muss entweder in GROUP BY stehen oder in einer Aggregatfunktion.

## HAVING statt WHERE
`WHERE` filtert einzelne Zeilen VOR dem Gruppieren, `HAVING` filtert Gruppen DANACH: `... GROUP BY abteilung HAVING COUNT(*) > 5` zeigt nur Abteilungen mit mehr als fünf Mitarbeitern.
