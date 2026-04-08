"""BatchJob API 테스트"""
from fastapi.testclient import TestClient


def _create_conn(client: TestClient, name: str) -> str:
    r = client.post("/api/connections", json={
        "name": name,
        "db_type": "POSTGRESQL",
        "host": "localhost",
        "port": 5432,
        "database_name": "test",
        "username": "u",
        "password": "p",
    })
    return r.json()["id"]


def _sample_job(src_id: str, tgt_id: str) -> dict:
    return {
        "name": "test-batch",
        "source_connection_profile_id": src_id,
        "target_connection_profile_id": tgt_id,
        "source_sql": "SELECT emp_id, emp_name FROM employees_src",
        "target_sql": (
            "INSERT INTO employees_dst(emp_id, emp_name) VALUES (:emp_id, :emp_name) "
            "ON CONFLICT (emp_id) DO UPDATE SET emp_name=:emp_name"
        ),
    }


def test_batch_job_create(client: TestClient):
    """유효한 배치 작업 생성"""
    src = _create_conn(client, "src-conn")
    tgt = _create_conn(client, "tgt-conn")
    r = client.post("/api/batch-jobs", json=_sample_job(src, tgt))
    assert r.status_code == 201
    assert r.json()["name"] == "test-batch"


def test_batch_job_invalid_source_sql(client: TestClient):
    """Source SQL이 SELECT가 아니면 422"""
    src = _create_conn(client, "src2")
    tgt = _create_conn(client, "tgt2")
    job = _sample_job(src, tgt)
    job["source_sql"] = "DELETE FROM employees_src"
    r = client.post("/api/batch-jobs", json=job)
    assert r.status_code == 422


def test_batch_job_invalid_target_sql(client: TestClient):
    """Target SQL이 INSERT/MERGE가 아니면 422"""
    src = _create_conn(client, "src3")
    tgt = _create_conn(client, "tgt3")
    job = _sample_job(src, tgt)
    job["target_sql"] = "SELECT * FROM employees_dst"
    r = client.post("/api/batch-jobs", json=job)
    assert r.status_code == 422


def test_batch_job_manual_run_enqueue(client: TestClient):
    """수동 실행이 QUEUED 상태로 등록된다"""
    src = _create_conn(client, "src4")
    tgt = _create_conn(client, "tgt4")
    create_r = client.post("/api/batch-jobs", json=_sample_job(src, tgt))
    job_id = create_r.json()["id"]

    run_r = client.post(f"/api/batch-jobs/{job_id}/run", json={"params": {}})
    assert run_r.status_code == 200
    run = run_r.json()
    assert run["status"] == "QUEUED"
    assert run["trigger_type"] == "MANUAL"
