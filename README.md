# Lernhelfer – lokale Lern-KI mit Quellenangabe

Ein kleiner Lernhelfer für Auszubildende in der Fachinformatik: Er beantwortet Fragen **nur aus eigenen Lerntexten**
(Python- und SQL-Grundlagen), zeigt **woher** die Antwort stammt und hat einen **Tipp-Modus**, der die Lösung
nicht verrät. Alles läuft lokal – kein Cloud-Dienst, keine Daten verlassen das Netz.

## Idee und Forschungsfrage
Sprachmodelle erfinden gern Antworten und verraten in der Ausbildung oft sofort die Lösung.
Dieses Projekt misst zwei Dinge:
1. **Findet die Suche die richtige Textstelle?** Vergleich Vektorsuche, Volltextsuche und beides kombiniert.
2. **Hält sich der Tipp-Modus zurück?** „Lösungsleck-Quote“: wie oft Modus B die Lösung doch verrät.

## Aufbau
```
Frage ──► Suche (PostgreSQL + pgvector) ──► 4 Textstellen ──► Sprachmodell (Ollama) ──► Antwort + [Quelle]
             ▲                                                   Modus A: erklären
     Lerntexte (Markdown, je Abschnitt ein Vektor)               Modus B: nur Denkanstoß
```
| Teil | Datei | Was es zeigt |
|---|---|---|
| Einlesen | `app/einlesen.py` | Text an Überschriften zerlegen, Embeddings (bge-m3), speichern |
| Suche | `app/suche.py` | Vektorsuche als **eine SQL-Abfrage** (`ORDER BY embedding <=> $1`), Volltext (`tsvector`, deutsch), Kombination per Reciprocal Rank Fusion |
| Antwort | `app/antwort.py` | Prompt „nur aus diesen Stellen, Quelle nennen“, Modus A/B |
| Webseite | `app/main.py` | eine Seite, Quellen aufklappbar |
| Messung | `messung/` | 30 Testfragen mit automatischer Prüfung, Ergebnis als CSV + Tabelle |
| Tests | `tests/` | Einheiten-Tests + Tests gegen echte pgvector-Datenbank (ohne Modell), CI per GitHub Actions |

## Starten
Voraussetzung: Docker und [Ollama](https://ollama.com) mit `ollama pull gemma4:12b` und `ollama pull bge-m3`
(für schwächere Rechner ein kleineres Modell in `.env` eintragen).
```bash
cp .env.example .env          # Passwort und OLLAMA_URL anpassen
docker compose up -d --build
docker compose exec app python -m app.einlesen   # Lerntexte einlesen
# Browser: http://127.0.0.1:8765
```
Eigene Lerntexte: Markdown-Dateien in `lerntexte/` (eine `# Überschrift`, Abschnitte mit `## `), danach neu einlesen.

## Messen
```bash
docker compose exec app python -m messung.messen --nur-suche
docker compose exec app python -m messung.messen --modelle gemma4:12b,<kleines-modell>
```
Ergebnisse landen in `messung/ergebnisse/` (Datum im Dateinamen).

## Ergebnisse
*Folgt nach dem ersten Messlauf.*

## Tests
```bash
pip install -r requirements-dev.txt
TEST_DATENBANK_URL=postgresql://… pytest -q    # ohne Variable laufen nur die Einheiten-Tests
```

## Grenzen
- 13 kurze Lerntexte – die Messung sagt etwas über diesen Aufbau, nicht über Lernerfolg.
- Die Prüfung der Antworten arbeitet mit Stichworten; das ist schnell und reproduzierbar, aber grob.
- Ein Probelauf mit Lernenden (Vortest/Nachtest) ist geplant, aber nicht Teil dieses Stands.

## Hinweis zur Entstehung
Gerüst, Tests und Entwürfe der Lerntexte sind mit Hilfe eines KI-Assistenten (Claude) entstanden;
Konzept, Auswahl der Inhalte, Überarbeitung und Bewertung stammen von mir.
