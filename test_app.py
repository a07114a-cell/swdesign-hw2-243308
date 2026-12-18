from app import app, VERSION

def test_health():
    r = app.test_client().get("/health")
    assert r.get_json() == {"status": "ok", "version": VERSION}

def test_seats():
    r = app.test_client().get("/seats")
    assert r.status_code == 200
    assert "A1" in r.get_json()

def test_seats_floor_on(monkeypatch):
    monkeypatch.setenv("FEATURE_FLOOR", "on")
    r = app.test_client().get("/seats")
    assert {"seat": "A1", "floor": 1} in r.get_json()
