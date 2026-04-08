"""Connection API 테스트"""
from fastapi.testclient import TestClient


_SAMPLE = {
    "name": "test-conn",
    "db_type": "POSTGRESQL",
    "host": "localhost",
    "port": 5432,
    "database_name": "test_db",
    "username": "user",
    "password": "pass",
}


def test_connection_list_empty(client: TestClient):
    """초기 상태에서 목록은 비어있다"""
    r = client.get("/api/connections")
    assert r.status_code == 200
    assert r.json() == []


def test_connection_create(client: TestClient):
    """접속 정보 생성 성공"""
    r = client.post("/api/connections", json=_SAMPLE)
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "test-conn"
    assert "id" in data
    # 비밀번호는 응답에 포함되지 않음
    assert "password" not in data
    assert "password_enc" not in data


def test_connection_get(client: TestClient):
    """생성 후 단건 조회"""
    create_r = client.post("/api/connections", json=_SAMPLE)
    conn_id = create_r.json()["id"]

    get_r = client.get(f"/api/connections/{conn_id}")
    assert get_r.status_code == 200
    assert get_r.json()["id"] == conn_id


def test_connection_not_found(client: TestClient):
    r = client.get("/api/connections/nonexistent")
    assert r.status_code == 404


def test_connection_delete(client: TestClient):
    """소프트 삭제 후 다시 조회하면 404"""
    create_r = client.post("/api/connections", json=_SAMPLE)
    conn_id = create_r.json()["id"]

    del_r = client.delete(f"/api/connections/{conn_id}")
    assert del_r.status_code == 200

    get_r = client.get(f"/api/connections/{conn_id}")
    assert get_r.status_code == 404


def test_invalid_db_type(client: TestClient):
    """잘못된 db_type은 422 반환"""
    invalid = {**_SAMPLE, "db_type": "MYSQL"}
    r = client.post("/api/connections", json=invalid)
    assert r.status_code == 422
