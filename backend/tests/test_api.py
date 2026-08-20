import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.db import Base, engine

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_comparison_endpoint():
    response = client.get("/api/comparison")
    assert response.status_code == 200
    data = response.json()
    assert "molina" in data
    assert "centene" in data
    assert data["molina"]["payor_name"] == "Molina Healthcare"
    assert data["centene"]["payor_name"] == "Centene Corporation"
    assert len(data["molina"]["metrics"]) > 0
    assert len(data["centene"]["metrics"]) > 0


def test_scores_endpoint():
    response = client.get("/api/scores")
    assert response.status_code == 200
    data = response.json()
    assert "molina" in data
    assert "centene" in data
    assert "winner" in data
    assert "explanation" in data
    assert "methodology" in data
    assert data["molina"]["composite_score"] > 0
    assert data["centene"]["composite_score"] > 0


def test_citations_endpoint():
    response = client.get("/api/citations")
    assert response.status_code == 200
    data = response.json()
    assert "citations" in data
    assert len(data["citations"]) > 0
    for citation in data["citations"]:
        assert "source_url" in citation
        assert "source_name" in citation
        assert "fetched_date" in citation


def test_refresh_endpoint():
    response = client.post("/api/refresh")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "loaded"


def test_comparison_has_five_core_metrics():
    response = client.get("/api/comparison")
    data = response.json()
    core_metrics = {"quality_score", "medicaid_members", "states_served", "covered_services", "hedis_rating"}
    molina_metric_names = {m["metric_name"] for m in data["molina"]["metrics"]}
    centene_metric_names = {m["metric_name"] for m in data["centene"]["metrics"]}
    assert core_metrics.issubset(molina_metric_names)
    assert core_metrics.issubset(centene_metric_names)


def test_every_metric_has_source():
    response = client.get("/api/comparison")
    data = response.json()
    for payor_key in ["molina", "centene"]:
        for metric in data[payor_key]["metrics"]:
            assert metric["source"]["url"] is not None
            assert metric["source"]["name"] is not None
            assert len(metric["source"]["url"]) > 0
