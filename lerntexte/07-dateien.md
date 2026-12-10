# Dateien lesen und schreiben

## Öffnen mit with
```python
with open("notizen.txt", "r", encoding="utf-8") as datei:
    inhalt = datei.read()
```
`with` schließt die Datei automatisch, auch bei einem Fehler. Modi: `"r"` lesen, `"w"` schreiben (überschreibt!), `"a"` anhängen. `encoding="utf-8"` immer angeben, sonst gibt es unter Windows Probleme mit Umlauten.

## Zeilenweise lesen
`for zeile in datei:` liest eine Zeile nach der anderen – spart Speicher bei großen Dateien. `zeile.strip()` entfernt den Zeilenumbruch am Ende.

## CSV-Dateien
Für Tabellen das Modul `csv` nutzen: `csv.DictReader(datei, delimiter=";")` liefert jede Zeile als Dictionary mit den Spaltennamen als Schlüssel. Deutsche Excel-Dateien nutzen meist `;` als Trennzeichen.
