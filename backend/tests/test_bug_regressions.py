from fastapi.testclient import TestClient
from app.main import app
from app.modules.ingestion.normalizer import validate_and_classify_measurement

client = TestClient(app)


def test_exposure_log_and_dashboard_routes():
    sess = client.post("/v1/session")
    assert sess.status_code == 200
    token = sess.json()["session_token"]
    headers = {"x-session-token": token}

    dash_res = client.get("/v1/dashboard", headers=headers)
    assert dash_res.status_code == 200
    assert "clean_air_score" in dash_res.json()


def test_normalizer_returns_str_unit_and_valid_status():
    status, unit = validate_and_classify_measurement("PM2.5", 45.0)
    assert status == "VALID"
    assert isinstance(unit, str)
    assert unit == "ug/m3"
