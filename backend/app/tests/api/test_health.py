"""health endpoint API 테스트"""
from fastapi.testclient import TestClient


def test_health_ok(client: TestClient):
    """health endpoint가 200을 반환한다"""
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert "status" in body
    assert "db" in body
