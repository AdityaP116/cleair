from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_security_headers_present():
    res = client.get("/v1/health")
    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
    assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "geolocation=(self)" in res.headers.get("Permissions-Policy", "")


def test_contact_form_valid_and_invalid():
    ok = client.post("/v1/contact", json={
        "name": "Aarav",
        "email": "aarav@example.com",
        "subject": "Pilot Inquiry",
        "message": "Interested in campus monitoring.",
    })
    assert ok.status_code == 200
    assert ok.json()["status"] in ("sent", "queued", "received")

    bad = client.post("/v1/contact", json={
        "name": "Aarav",
        "email": "not-an-email",
        "message": "Hello",
    })
    assert bad.status_code == 422


def test_seo_and_404_routes():
    assert client.get("/robots.txt").status_code == 200
    assert "Sitemap:" in client.get("/robots.txt").text

    sm = client.get("/sitemap.xml")
    assert sm.status_code == 200
    assert "<urlset" in sm.text

    not_found_api = client.get("/v1/nonexistent-endpoint")
    assert not_found_api.status_code == 404
    assert not_found_api.json()["detail"] == "Not Found"

    not_found_web = client.get("/nonexistent-page")
    assert not_found_web.status_code == 404
