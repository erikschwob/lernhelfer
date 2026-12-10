# SQL: Daten abfragen mit SELECT und WHERE

## Grundform
```sql
SELECT name, gehalt FROM mitarbeiter WHERE abteilung = 'IT' ORDER BY gehalt DESC LIMIT 5;
```
`SELECT` wählt Spalten (`*` = alle), `FROM` die Tabelle, `WHERE` filtert Zeilen, `ORDER BY` sortiert (`ASC` aufsteigend, `DESC` absteigend), `LIMIT` begrenzt die Anzahl.

## Bedingungen
Vergleiche `=`, `<>`, `<`, `>`, verknüpft mit `AND`, `OR`, `NOT`. `BETWEEN 10 AND 20` (Grenzen inklusive), `IN ('IT', 'HR')`, `LIKE 'M%'` (Text beginnt mit M; `%` = beliebig viele Zeichen, `_` = genau eins).

## NULL
`NULL` heißt „unbekannt“. Ein Vergleich `= NULL` ist nie wahr – richtig ist `IS NULL` bzw. `IS NOT NULL`.

## Reihenfolge der Ausführung
Die Datenbank arbeitet logisch in dieser Reihenfolge: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT. Deshalb kann man einen Spalten-Alias aus SELECT nicht in WHERE benutzen.
