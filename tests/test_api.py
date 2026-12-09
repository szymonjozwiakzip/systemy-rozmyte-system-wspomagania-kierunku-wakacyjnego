from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ranking_defaults():
    body = client.post("/api/ranking", json={}).json()
    scores = [r["score"] for r in body["results"]]
    assert scores == sorted(scores, reverse=True)
    assert len(body["criteria"]) == 3
    assert len(body["results"][0]["aggregated"]) == len(body["output_x"])


def test_unknown_airport():
    assert client.post("/api/ranking", json={"airport": "XXX"}).status_code == 422


def test_options_and_model():
    assert client.get("/api/options").json()["defaults"]["airport"] == "WAW"
    model = client.get("/api/model").json()
    assert {p["profile"] for p in model["profiles"]} == {"city_break", "wypoczynek"}
