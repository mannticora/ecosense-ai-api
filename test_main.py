from botocore.exceptions import ClientError
from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app

client = TestClient(app)

VALID_KEY = "test-only-key"


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_sentiment_without_api_key_fails():
    response = client.post(
        "/analyze/sentiment",
        json={"text": "test"}
    )
    assert response.status_code == 401


def test_sentiment_with_wrong_api_key_fails():
    response = client.post(
        "/analyze/sentiment",
        headers={"X-API-Key": "clave_incorrecta"},
        json={"text": "test"}
    )
    assert response.status_code == 403


@patch("main.client.analyze_sentiment")
def test_sentiment_with_valid_key_succeeds(mock_analyze):
    # Simulamos la respuesta de Azure sin gastar créditos reales
    mock_result = type("MockResult", (), {
        "sentiment": "positive",
        "confidence_scores": type("Scores", (), {
            "positive": 0.95,
            "neutral": 0.04,
            "negative": 0.01
        })()
    })()
    mock_analyze.return_value = [mock_result]

    response = client.post(
        "/analyze/sentiment",
        headers={"X-API-Key": VALID_KEY},
        json={"text": "I love this app"}
    )

    assert response.status_code == 200
    assert response.json()["sentiment"] == "positive"


@patch("main.bedrock_client.converse")
@patch("main.requests.get")
def test_live_air_quality_endpoint(mock_get, mock_converse):
    # Simula respuesta de la CDMX Air Quality API
    mock_get.return_value.json.return_value = [{
        "id": 1, "station": "TEST", "zone": "Norte",
        "pollutant": "pm25", "value": 50.0, "unit": "µg/m³",
        "timestamp": "2026-01-01T00:00:00"
    }]

    # Simula respuesta de Claude en Bedrock, con un bloque de razonamiento
    mock_converse.return_value = {"output": {"message": {"content": [
        {"reasoningContent": {"reasoningText": {"text": ""}}},
        {"text": "Análisis de prueba"}
    ]}}}

    response = client.get(
        "/analyze/live-air-quality/pm25",
        headers={"X-API-Key": VALID_KEY}
    )

    assert response.status_code == 200
    assert response.json()["zone"] == "Norte"
    assert response.json()["ai_analysis"] == "Análisis de prueba"


@patch("main.bedrock_client.converse")
def test_bedrock_error_returns_502(mock_converse):
    mock_converse.side_effect = ClientError(
        {"Error": {"Code": "AccessDeniedException", "Message": "denied"}}, "Converse"
    )

    response = client.post(
        "/analyze/environmental",
        headers={"X-API-Key": VALID_KEY},
        json={"pollutant": "o3", "value": 42.0, "unit": "ppb"}
    )

    assert response.status_code == 502


def test_dashboard_has_no_api_key():
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert "const KEY" not in response.text
