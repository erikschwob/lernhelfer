# SQL: Daten ändern und Transaktionen

## INSERT, UPDATE, DELETE
```sql
INSERT INTO kunde (name, ort) VALUES ('Ada', 'Halle');
UPDATE kunde SET ort = 'Leipzig' WHERE id = 7;
DELETE FROM kunde WHERE id = 7;
```
Achtung: `UPDATE` oder `DELETE` OHNE `WHERE` betrifft ALLE Zeilen der Tabelle. Vorher mit einem `SELECT` und derselben WHERE-Bedingung prüfen, welche Zeilen getroffen werden.

## Transaktionen
Mehrere Änderungen, die nur gemeinsam Sinn ergeben (Überweisung: abbuchen UND gutschreiben), gehören in eine Transaktion: `BEGIN; … COMMIT;`. Geht etwas schief, macht `ROLLBACK` alles seit `BEGIN` rückgängig.

## ACID
Transaktionen garantieren: Atomarität (alles oder nichts), Konsistenz (Regeln bleiben erfüllt), Isolation (parallele Transaktionen stören sich nicht), Dauerhaftigkeit (nach COMMIT gespeichert, auch nach Stromausfall).
