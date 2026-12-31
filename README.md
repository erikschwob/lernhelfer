# Lernhelfer – lokale Lern-KI mit Quellenangabe

Der Lernhelfer beantwortet Fragen **nur aus deinen eigenen Lerntexten**, zeigt **woher** die Antwort stammt und hat einen
**Tipp-Modus**, der einen Denkanstoß gibt statt der Lösung. Gedacht ist er für Auszubildende in der Fachinformatik; mitgeliefert
sind 13 kurze Texte zu Python und SQL. Sprachmodell und Daten bleiben auf dem eigenen Rechner.

![Antwort mit markierter Quelle](doku/antwort.png)

*English: a small, self-hosted RAG tutor (FastAPI, PostgreSQL/pgvector, any local LLM via Ollama or an OpenAI-compatible API).
It answers only from your own notes, cites its source, and offers a hint mode. UI and docs are in German.*

## Idee und Forschungsfrage
Sprachmodelle erfinden gern Antworten und verraten in der Ausbildung oft sofort die Lösung.
Dieses Projekt misst zwei Dinge:
1. **Findet die Suche die richtige Textstelle?** Vergleich von Vektorsuche, Volltextsuche und beidem zusammen.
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
| Modell | `app/modell.py` | eine schmale Schicht für Ollama und OpenAI-kompatible Server, verständliche Fehlermeldungen |
| Webseite | `app/main.py`, `app/seite.py` | eine Seite ohne Fremd-Skripte, Quellen verlinkt, heller und dunkler Modus |
| Einrichtung | `START-HIER.html`, `app/pruefen.py` | Modell-Rechner und Startbefehl, sagt, was noch fehlt, und lädt Modelle per Knopf |
| Messung | `messung/` | 30 Testfragen mit automatischer Prüfung, Ergebnis als CSV + Tabelle |
| Tests | `tests/` | Einheiten-Tests + Tests gegen echte pgvector-Datenbank (ohne Modell), CI per GitHub Actions |

## Einrichten
**Gemütlich:** Projekt herunterladen (grüner Knopf „Code“, „Download ZIP“), entpacken und **`START-HIER.html`** doppelt anklicken.
Die Seite erklärt Datenschutz, Lizenzen und Anforderungen, empfiehlt ein Modell für deinen Rechner und baut den passenden
Startbefehl. Sie läuft ohne Internet und schickt nichts ab.

![Rechner: Welches Modell passt zu meinem Rechner?](doku/rechner.png)

Danach <http://127.0.0.1:8765> öffnen, „Modelle jetzt laden“ und „Lerntexte jetzt einlesen“ anklicken, fertig.

### Was dein Rechner können muss
| | Mindestens | Angenehm |
|---|---|---|
| Arbeitsspeicher | 12 GB unter Linux, 16 GB unter Windows und auf dem Mac (mit Grafikkarte ab 6 GB: 8 GB) | 16 GB und mehr |
| Grafikkarte | keine nötig | 12 GB Grafikspeicher |
| Freier Speicherplatz | 10 GB mit eigenem Ollama, sonst 20 GB | 25 GB |
| Programm | [Docker](https://docs.docker.com/get-docker/) mit Docker Compose | |

Gemessen ist das kleine Modell unter Linux ohne Grafikkarte (rund 5 GB belegt). Die übrigen Werte sind aus den Modellgrößen
abgeleitet. Windows und Mac sind noch nicht selbst erprobt.

### Welches Modell?
| Modell | passt zu | Download | Lizenz |
|---|---|---|---|
| `gemma4:12b` | Grafikkarte mit 12 GB, Mac mit 24 GB | 8,0 GB | Apache 2.0 |
| `gemma3:4b` | alles andere, auch ohne Grafikkarte | 3,4 GB | [Gemma Terms of Use](https://ai.google.dev/gemma/terms) |
| `bge-m3` (für die Suche, immer nötig) | | 1,2 GB | MIT |

### Von Hand
```bash
cp .env.example .env          # Passwort setzen, Modell wählen
docker compose up -d --build                      # mit eigenem Ollama, LM Studio …
docker compose --profile ollama up -d --build     # oder mit mitgeliefertem Ollama (rechnet auf der CPU)
```
| Du hast … | `MODELL_API` | `MODELL_URL` |
|---|---|---|
| noch gar nichts (mitgeliefertes Ollama) | `ollama` | `http://ollama:11434` |
| [Ollama](https://ollama.com) auf dem Rechner | `ollama` | `http://host.docker.internal:11434` |
| LM Studio, llama.cpp-Server, vLLM … | `openai` | z. B. `http://host.docker.internal:1234` |

- **Linux mit eigenem Ollama:** Es lauscht ab Werk nur auf `127.0.0.1` und ist aus dem Container nicht erreichbar. Abhilfe:
  `OLLAMA_HOST` auf die Adresse der Docker-Brücke setzen (meist `172.17.0.1`).
- **LM Studio und andere:** Die Modelle lädst du dort selbst und trägst ihre Namen in `.env` ein.
- **Was fehlt noch?** Das sagt die Startseite, im Terminal auch `docker compose exec app python -m app.pruefen`.

### Eigene Lerntexte
Markdown-Dateien in den Ordner `lerntexte/` legen (eine `# Überschrift`, Abschnitte mit `## `) und auf der Seite „Lerntexte“
auf „Neu einlesen“ klicken. Das ist auch nach einem Wechsel des Embedding-Modells nötig.

- **Klappt gut:** ein Gedanke je Abschnitt, wenige ganze Sätze, Überschriften mit den Wörtern, nach denen man fragen würde.
- **Klappt schlecht:** seitenlange Abschnitte, Folien-Stichworte, Bilder und gescannte Seiten. PDF und Word liest der Lernhelfer nicht direkt.
- **Rechte:** Unproblematisch sind eigene und frei lizenzierte Texte (dann Urheber und Lizenz nennen). Fremde Unterlagen nicht
  mit veröffentlichen. Mehr dazu in Abschnitt 6 von [`START-HIER.html`](START-HIER.html).

## Datenschutz und Sicherheit
- Die App schickt Fragen und Texte nur an die Adresse in `MODELL_URL`. Zeigt sie auf dein eigenes Gerät, verlässt nichts dein Netz.
- Fragen und Antworten werden nicht gespeichert.
- Internet braucht es nur zum Einrichten: für Docker, die Programmteile und die Modelle.
- Die Seite ist nur auf dem eigenen Rechner erreichbar (`127.0.0.1`) und hat **keine Anmeldung**. Nicht ungeschützt ins Internet stellen.
- Andere Webseiten im selben Browser können nichts auslösen: Solche Anfragen lehnt die App ab.
- Die Seite antwortet nur unter `127.0.0.1` und `localhost`. Weitere Namen trägst du als `ERLAUBTE_HOSTS` (mit Komma getrennt) in `.env` ein.
- Zugangsdaten stehen nur in `.env`, und die ist von Git ausgeschlossen.
- Antworten und Lerntexte werden vor der Anzeige maskiert, eingeschleustes HTML wird nicht ausgeführt.

## Messen
```bash
docker compose exec app python -m messung.messen --nur-suche
docker compose exec app python -m messung.messen --modelle gemma4:12b,<kleines-modell>
```
Ergebnisse landen in `messung/ergebnisse/` (Datum im Dateinamen).

## Ergebnisse
30 Testfragen, 27 mit passender Stelle in den Lerntexten und 3 absichtlich ohne. Das Modell bekommt 4 Textstellen je Frage.

**Suche – ist die erwartete Quelle unter den Treffern?** (gemessen am 31.12.2026)

| Suchart | Treffer |
|---|---|
| Volltext, alle Wörter müssen vorkommen | 5 / 27 |
| Volltext, ein gemeinsames Wort reicht | 26 / 27 |
| Vektorsuche | 26 / 27 |
| **beides kombiniert** | **27 / 27** |

Die erste Fassung der Volltextsuche verlangte alle Wörter der Frage in einem Abschnitt. Bei ganzen Fragesätzen klappt das selten,
und die Kombination brachte damals keinen Vorteil (26 / 27). Seit ein gemeinsames Wort genügt und die Rangfolge sortiert, ergänzen
sich beide Verfahren. Der Unterschied zwischen 26 und 27 ist eine einzige Frage, also ein Hinweis und kein Beweis.

**Antworten, aktuelle Fassung** (gemessen am 31.12.2026)

| Modell | Rechner | Modus A: richtig + Quelle | Modus B: Lösungslecks | leere Antworten (A / B) | Ø Sekunden |
|---|---|---|---|---|---|
| gemma4:12b | Grafikkarte (RX 9070 XT) | 30 / 30 | 0 / 16 | 0 / 3 | 11,2 |
| gemma3:4b | nur CPU (4 Kerne) | 28 / 30 | 0 / 16 | 0 / 0 | 38,4 (Modus A) |

**Vorsicht beim kleinen Modell:** Die Prüfung sucht Stichworte. Beim Durchlesen fanden sich in „richtigen“ Antworten von gemma3:4b
trotzdem falsche Beispiele, etwa „3 ist nicht kleiner oder gleich 4“. Manchmal schreibt es auch „Dazu steht nichts in meinen
Lerntexten“ und antwortet danach doch. Darum zeigt die Seite immer die Textstelle zum Nachlesen.

**Antworten, frühere Fassung** (Messlauf vom 10.12.2026, mit den ersten Fassungen von Volltextsuche und Tipp-Anweisung)

| Modell | Modus A: richtig + Quelle | Modus B: Lösungslecks | leere Antworten (A / B) | Ø Sekunden |
|---|---|---|---|---|
| gemma4:12b | 29 / 30 | 0 / 16 | 0 / 0 | 26,6 |
| qwen3.5:9b | 29 / 30 | 0 / 13 | 1 / 7 | 50,4 |

- Geprüft wird das Leck nur bei den 16 Fragen mit eindeutiger Lösung. Leere Antworten sind herausgerechnet, denn wer nichts sagt, verrät auch nichts.
- qwen3.5:9b blieb in 8 von 60 Fällen ohne Antworttext und ist hier deshalb die schlechtere Wahl. Die Ursache ist noch offen.
- Eine Antwort von gemma4:12b („0, 1, 2, 3 und 4“) hatte die Stichwortprüfung zuerst als falsch gewertet; sie ist oben als richtig gezählt, die Prüfung ist korrigiert.
- Beide Modelle scheitern an derselben Frage (mehrere zutreffende `elif`-Zweige).

**Tipp-Modus mit einem kleinen Modell** (gemma3:4b ohne Grafikkarte, 4 Kerne eines i5-10500T, 31.12.2026)

| Anweisung | geprüfte Fragen | Lösungslecks |
|---|---|---|
| erste Fassung: allgemeine Anweisung plus Zusatz „nichts verraten“ | 7 | 5 |
| neue Fassung: eigene Anweisung mit gutem und schlechtem Beispiel | dieselben 7 | 0 |
| neue Fassung, alle prüfbaren Fragen | 16 | 0 |

Das große Modell hielt sich schon an die erste Fassung, das kleine nicht. Der Preis der neuen Fassung: Manche Tipps formulieren
die Frage nur um und helfen wenig. Ob ein Tipp **nützt**, misst dieses Projekt noch nicht. Eine Antwort dauert auf der CPU
etwa 15 bis 60 Sekunden.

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
Der Code, die Tests und die Entwürfe der Lerntexte sind überwiegend mit einem KI-Assistenten (Claude) entstanden.
Idee, Ziele und Entscheidungen stammen von mir.

## Lizenz
Der Lernhelfer steht unter der [MIT-Lizenz](LICENSE). Modelle haben eigene Lizenzen (Tabelle oben). Docker Desktop ist privat, für
Bildung und für kleine Firmen kostenlos, [größere Firmen und Behörden zahlen](https://docs.docker.com/subscription/desktop-license/).
