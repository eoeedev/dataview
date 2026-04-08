"""DataView API 테스트"""
from fastapi.testclient import TestClient


def _create_conn(client: TestClient) -> str:
    r = client.post("/api/connections", json={
        "name": "dv-test-conn",
        "db_type": "POSTGRESQL",
        "host": "localhost",
        "port": 5432,
        "database_name": "test",
        "username": "u",
        "password": "p",
    })
    return r.json()["id"]


def test_data_view_create_success(client: TestClient):
    """유효한 SELECT SQL로 데이터 뷰 생성"""
    conn_id = _create_conn(client)
    r = client.post("/api/data-views", json={
        "name": "test-view",
        "connection_profile_id": conn_id,
        "sql_text": "SELECT * FROM employees WHERE dept = :dept",
        "params": [
            {
                "param_name": "dept",
                "label": "부서",
                "param_type": "STRING",
                "is_required": True,
            }
        ],
    })
    assert r.status_code == 201
    view = r.json()
    assert view["name"] == "test-view"
    assert len(view["params"]) == 1


def test_data_view_invalid_sql_rejected(client: TestClient):
    """DELETE SQL은 QueryGuard에 의해 422로 거부된다"""
    conn_id = _create_conn(client)
    r = client.post("/api/data-views", json={
        "name": "bad-view",
        "connection_profile_id": conn_id,
        "sql_text": "DELETE FROM employees",
    })
    assert r.status_code == 422


def test_data_view_list(client: TestClient):
    conn_id = _create_conn(client)
    client.post("/api/data-views", json={
        "name": "view1",
        "connection_profile_id": conn_id,
        "sql_text": "SELECT 1",
    })
    r = client.get("/api/data-views")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_data_view_delete(client: TestClient):
    conn_id = _create_conn(client)
    create_r = client.post("/api/data-views", json={
        "name": "to-delete",
        "connection_profile_id": conn_id,
        "sql_text": "SELECT 1",
    })
    view_id = create_r.json()["id"]

    del_r = client.delete(f"/api/data-views/{view_id}")
    assert del_r.status_code == 200

    get_r = client.get(f"/api/data-views/{view_id}")
    assert get_r.status_code == 404
