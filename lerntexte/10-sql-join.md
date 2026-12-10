# SQL: Tabellen verbinden mit JOIN

## Warum JOIN?
Daten stehen verteilt in mehreren Tabellen, verbunden über Schlüssel: `bestellung.kunde_id` verweist auf `kunde.id` (Fremdschlüssel → Primärschlüssel). JOIN führt sie für eine Abfrage zusammen.

## INNER JOIN
```sql
SELECT k.name, b.datum FROM kunde k JOIN bestellung b ON b.kunde_id = k.id;
```
Liefert nur Zeilen, zu denen es in BEIDEN Tabellen einen Partner gibt. Kunden ohne Bestellung fehlen.

## LEFT JOIN
`FROM kunde k LEFT JOIN bestellung b ON b.kunde_id = k.id` liefert ALLE Kunden; wo keine Bestellung existiert, sind die Spalten von `b` NULL. So findet man z. B. Kunden ohne Bestellung: `WHERE b.id IS NULL`.

## Häufiger Fehler
Fehlt die `ON`-Bedingung, entsteht ein Kreuzprodukt: jede Zeile mit jeder kombiniert (1000 × 1000 = eine Million Zeilen).
