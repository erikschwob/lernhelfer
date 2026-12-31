-- Eine Tabelle reicht: jede Zeile ist ein Abschnitt eines Lerntextes.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS abschnitt (
    id         serial PRIMARY KEY,
    quelle     text    NOT NULL,          -- Dateiname des Lerntextes, z. B. 03-schleifen.md
    ueberschrift text  NOT NULL,          -- Überschrift des Abschnitts (wird als Quelle angezeigt)
    inhalt     text    NOT NULL,
    embedding  vector(1024) NOT NULL,     -- bge-m3: 1024 Zahlen; einlesen.py passt die Länge an
    volltext   tsvector GENERATED ALWAYS AS (to_tsvector('german', ueberschrift || ' ' || inhalt)) STORED,
    UNIQUE (quelle, ueberschrift)
);

-- Index für die Volltextsuche; bei ~100 Abschnitten braucht die Vektorsuche keinen eigenen Index.
CREATE INDEX IF NOT EXISTS abschnitt_volltext ON abschnitt USING gin (volltext);
