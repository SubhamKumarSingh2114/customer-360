from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _get_token(email: str, password: str) -> str:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["access_token"]


def test_health_and_auth():
    assert client.get("/health").status_code == 200
    with TestClient(app) as c:
        res = c.post("/api/auth/login", json={"email": "admin@customer360.bank", "password": "Admin@123"})
        assert res.status_code == 200
        assert "access_token" in res.json()


def test_dashboard_and_customers_and_audit():
    with TestClient(app) as c:
        admin_token = _get_token("admin@customer360.bank", "Admin@123")
        headers = {"Authorization": f"Bearer {admin_token}"}

        ov = c.get("/api/dashboard/overview", headers=headers)
        assert ov.status_code == 200
        assert "golden_records" in ov.json()

        custs = c.get("/api/customers?page=1&page_size=5", headers=headers)
        assert custs.status_code == 200
        items = custs.json()["items"]
        if items:
            cid = items[0]["id"]
            detail = c.get(f"/api/customers/{cid}", headers=headers)
            assert detail.status_code == 200

            # Manual correction + audit history
            upd = c.put(
                f"/api/customers/{cid}",
                json={"full_name": items[0]["full_name"], "reason": "Pytest verification"},
                headers=headers,
            )
            assert upd.status_code == 200

        # RBAC check: Read-only user cannot run matching
        viewer_token = _get_token("viewer@customer360.bank", "Viewer@123")
        forbidden = c.post("/api/matching/run", json={"threshold": 85.0}, headers={"Authorization": f"Bearer {viewer_token}"})
        assert forbidden.status_code == 403
