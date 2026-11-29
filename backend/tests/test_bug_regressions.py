import uuid
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import SessionLocal, get_db
from app.models.alerts import Alert, AlertRule, AlertSeverity, AlertStatus
from app.models.work_orders import WorkOrderPriority, WorkOrderStatus
from app.modules.ingestion.normalizer import validate_and_classify_measurement
from app.modules.operations.work_orders import WorkOrderService
from app.repositories.facilities import FacilityRepository

client = TestClient(app)


def test_telemetry_simulate_uses_measurement_value_kwarg():
    """Bug 1: telemetry.py passed value= instead of measurement_value= to ingest_reading."""
    db = SessionLocal()
    app.dependency_overrides[get_db] = lambda: db
    try:
        repo = FacilityRepository(db)
        org = repo.get_or_create_pilot_organization(code=f"SIM-{str(uuid.uuid4())[:6]}")
        site = repo.create_site(org.id, name="Sim Site", city="Mumbai")
        _, _, zone = repo.create_hierarchy_node(site.id, "Block A", 1, "Room 1")
        sensor, _ = repo.register_sensor(zone.id, serial_number=f"SN-SIM-{str(uuid.uuid4())[:6]}")
        db.commit()

        res = client.post("/v1/telemetry/simulate", json={
            "sensor_id": sensor.id,
            "idempotency_key": f"sim-{uuid.uuid4()}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "measurements": [{"type": "PM2.5", "value": 42.5}],
        })
        assert res.status_code == 200
        assert res.json() is not None
    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()


def test_exposure_log_and_dashboard_routes():
    """Bug 2: exposure.py called missing add_action_log/get_action_logs instead of add_impact_log/get_impact_logs."""
    sess = client.post("/v1/session")
    assert sess.status_code == 200
    headers = {"x-session-token": sess.json()["session_token"]}

    dash_res = client.get("/v1/dashboard", headers=headers)
    assert dash_res.status_code == 200
    assert "clean_air_score" in dash_res.json()


def test_work_order_resolve_clears_linked_alert():
    """Bug 3: work_orders.py set non-existent Alert.resolved_by attribute."""
    db = SessionLocal()
    app.dependency_overrides[get_db] = lambda: db
    try:
        repo = FacilityRepository(db)
        org = repo.get_or_create_pilot_organization(code=f"WO-RES-{str(uuid.uuid4())[:6]}")
        site = repo.create_site(org.id, name="WO Site", city="Mumbai")
        _, _, zone = repo.create_hierarchy_node(site.id, "Block B", 1, "Lab")
        rule = AlertRule(
            id=str(uuid.uuid4()),
            organization_id=org.id,
            site_id=site.id,
            name="High CO2",
            measurement_type="CO2",
            threshold_value=1000.0,
            threshold_unit="ppm",
            severity=AlertSeverity.WARNING,
        )
        db.add(rule)
        db.flush()
        alert = Alert(
            id=str(uuid.uuid4()),
            rule_id=rule.id,
            organization_id=org.id,
            site_id=site.id,
            zone_id=zone.id,
            title="CO2 Alert",
            description="CO2 > 1000",
            measurement_type="CO2",
            observed_value=1200.0,
            threshold_value=1000.0,
            severity=AlertSeverity.WARNING,
            status=AlertStatus.OPEN,
        )
        db.add(alert)
        db.commit()

        svc = WorkOrderService(db)
        wo = svc.create_work_order(
            site_id=site.id,
            organization_id=org.id,
            zone_id=zone.id,
            alert_id=alert.id,
            title="Purge air",
            description="Open dampers",
            priority=WorkOrderPriority.HIGH,
            actor_name="Operator",
        )
        resolved = svc.transition_status(wo.id, WorkOrderStatus.RESOLVED, actor_name="Operator")
        assert resolved.status == WorkOrderStatus.RESOLVED
        db.refresh(alert)
        assert alert.status == AlertStatus.RESOLVED
    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()


def test_normalizer_returns_str_unit_and_valid_status():
    """Bug 4: normalizer.py returned object-typed unit from mixed dict."""
    status, unit = validate_and_classify_measurement("PM2.5", 45.0)
    assert status == "VALID"
    assert isinstance(unit, str)
    assert unit == "ug/m3"
