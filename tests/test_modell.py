"""Beide Modell-Schnittstellen gegen einen nachgebauten Server (kein Modell nötig)."""
import httpx
import pytest

from app import einstellungen as E
from app import modell


@pytest.fixture
def server(monkeypatch):
    """Ersetzt den Netzzugriff; server.antwort = (Status, Inhalt) oder Ausnahme, server.anfragen = Mitschnitt."""
    class S:
        antwort, anfragen = (200, {}), []
    s = S(); s.anfragen = []

    def request(methode, url, json=None, headers=None, timeout=None):
        s.anfragen.append((methode, url, json, headers))
        if isinstance(s.antwort, Exception):
            raise s.antwort
        status, inhalt = s.antwort
        art = {"json": inhalt} if isinstance(inhalt, dict) else {"text": inhalt}
        return httpx.Response(status, request=httpx.Request(methode, url), **art)
    monkeypatch.setattr(httpx, "request", request)
    monkeypatch.setattr(E, "MODELL_URL", "http://modell")
    monkeypatch.setattr(E, "MODELL_SCHLUESSEL", "")
    return s


def test_ollama(server, monkeypatch):
    monkeypatch.setattr(E, "MODELL_API", "ollama")
    server.antwort = (200, {"message": {"content": " Hallo [1] "}})
    assert modell.chat("sys", "frage", "m") == "Hallo [1]"
    assert server.anfragen[0][1] == "http://modell/api/chat" and server.anfragen[0][2]["model"] == "m"
    server.antwort = (200, {"embeddings": [[1, 2]]})
    assert modell.embed(["a"]) == [[1, 2]]
    server.antwort = (200, {"models": [{"name": "bge-m3:latest"}]})
    assert modell.vorhanden("bge-m3", modell.modelle())


def test_openai_schnittstelle(server, monkeypatch):
    monkeypatch.setattr(E, "MODELL_API", "openai")
    monkeypatch.setattr(E, "MODELL_SCHLUESSEL", "geheim")
    server.antwort = (200, {"choices": [{"message": {"content": "Hallo"}}]})
    assert modell.chat("sys", "frage") == "Hallo"
    _, url, _, kopf = server.anfragen[0]
    assert url == "http://modell/v1/chat/completions" and kopf == {"Authorization": "Bearer geheim"}
    server.antwort = (200, {"data": [{"index": 1, "embedding": [2]}, {"index": 0, "embedding": [1]}]})
    assert modell.embed(["a", "b"]) == [[1], [2]]  # Reihenfolge richtet sich nach index
    server.antwort = (200, {"data": [{"id": "x"}]})
    assert modell.modelle() == ["x"]


@pytest.mark.parametrize("antwort, text", [
    (httpx.ConnectError("weg"), "nicht erreichbar"),
    (httpx.ReadTimeout("lahm"), "zu lange"),
    ((404, {}), "nicht gefunden"),
    ((500, {}), "Fehler 500"),
    ((200, "<html>"), "MODELL_API"),
    ((200, {"anderes": 1}), "MODELL_API"),
])
def test_fehler_werden_verstaendlich(server, monkeypatch, antwort, text):
    monkeypatch.setattr(E, "MODELL_API", "ollama")
    server.antwort = antwort
    with pytest.raises(modell.ModellFehler, match=text):
        modell.chat("sys", "frage")


def test_modell_laden_meldet_fortschritt(monkeypatch):
    zeilen = ['{"status":"pulling manifest"}', '{"digest":"a","total":100,"completed":50}',
              '{"digest":"b","total":100}', '{"digest":"a","total":100,"completed":100}', '{"status":"success"}']

    def antworte(inhalt, status=200):
        def handler(anfrage):
            assert anfrage.url == "http://modell/api/pull"
            return httpx.Response(status, text="\n".join(inhalt))
        echt = httpx.Client(transport=httpx.MockTransport(handler))
        monkeypatch.setattr(httpx, "stream", lambda *a, **k: echt.stream(*a, **k))
    monkeypatch.setattr(E, "MODELL_URL", "http://modell")
    stand = []
    antworte(zeilen); modell.laden("m", stand.append)
    assert stand == [50, 25, 50]
    for inhalt, status, text in ((['{"error":"pull model manifest: file does not exist"}'], 200, "lässt sich nicht laden"),
                                 ([""], 500, "Fehler 500"), (["<html>"], 200, "unterbrochen")):
        antworte(inhalt, status)
        with pytest.raises(modell.ModellFehler, match=text):
            modell.laden("m", stand.append)
