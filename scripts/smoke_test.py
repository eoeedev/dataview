"""
로컬 스모크 테스트.
실제 API 서버, 워커가 실행 중인 상태에서 주요 흐름을 자동으로 검증한다.

전제 조건:
  - PostgreSQL 기동 (webapp_meta, webapp_source, webapp_target)
  - API 서버 기동: cd backend && uvicorn app.main:app --reload
  - 워커 기동: cd backend && python -m app.worker.main
  - 샘플 데이터 삽입 완료

실행: python scripts/smoke_test.py
"""
import json
import sys
import time
from datetime import datetime

import requests

BASE = "http://localhost:8000"
# 중복 방지를 위해 실행마다 고유 suffix 사용
RUN_TS = datetime.now().strftime("%m%d%H%M%S")
STEP = 0
FAIL_COUNT = 0


def step(name: str) -> None:
    global STEP
    STEP += 1
    print(f"\n[Step {STEP}] {name}")


def ok(msg: str) -> None:
    print(f"  [OK] {msg}")


def fail(msg: str) -> None:
    global FAIL_COUNT
    FAIL_COUNT += 1
    print(f"  [FAIL] {msg}", file=sys.stderr)


def assert_eq(actual, expected, label: str) -> None:
    if actual == expected:
        ok(f"{label}: {actual}")
    else:
        fail(f"{label} — 기대: {expected}, 실제: {actual}")


def poll(url: str, target_status: str, timeout: int = 30, interval: int = 2) -> dict | None:
    """target_status가 될 때까지 polling한다."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.get(url)
        if r.status_code == 200:
            data = r.json()
            if data.get("status") == target_status:
                return data
        time.sleep(interval)
    return None


# ──────────────────────────────────────────────────────────
# Step 1: health check
# ──────────────────────────────────────────────────────────
step("health endpoint 확인")
try:
    r = requests.get(f"{BASE}/api/health", timeout=5)
    if r.status_code == 200:
        ok(f"health: {r.json()}")
    else:
        fail(f"status={r.status_code}")
except Exception as e:
    fail(f"API 서버에 연결할 수 없습니다: {e}")
    print("\n[!] API 서버가 실행 중인지 확인하세요.")
    print("  cd backend && uvicorn app.main:app --reload --port 8000")
    sys.exit(1)

# ──────────────────────────────────────────────────────────
# Step 2: source connection profile 생성
# ──────────────────────────────────────────────────────────
step("Source ConnectionProfile 생성")
r = requests.post(f"{BASE}/api/connections", json={
    "name": f"smoke-source-{RUN_TS}",
    "db_type": "POSTGRESQL",
    "host": "localhost",
    "port": 5432,
    "database_name": "webapp_source",
    "username": "webapp_user",
    "password": "webapp_pass",
})
if r.status_code in (200, 201):
    src_conn = r.json()
    ok(f"생성: {src_conn['id']}")
else:
    fail(f"status={r.status_code}, body={r.text[:200]}")
    src_conn = None

# ──────────────────────────────────────────────────────────
# Step 3: target connection profile 생성
# ──────────────────────────────────────────────────────────
step("Target ConnectionProfile 생성")
r = requests.post(f"{BASE}/api/connections", json={
    "name": f"smoke-target-{RUN_TS}",
    "db_type": "POSTGRESQL",
    "host": "localhost",
    "port": 5432,
    "database_name": "webapp_target",
    "username": "webapp_user",
    "password": "webapp_pass",
})
if r.status_code in (200, 201):
    tgt_conn = r.json()
    ok(f"생성: {tgt_conn['id']}")
else:
    fail(f"status={r.status_code}, body={r.text[:200]}")
    tgt_conn = None

# ──────────────────────────────────────────────────────────
# Step 4: connection test
# ──────────────────────────────────────────────────────────
if src_conn:
    step("Source 연결 테스트")
    r = requests.post(f"{BASE}/api/connections/{src_conn['id']}/test")
    if r.status_code == 200 and r.json().get("success"):
        ok("Source 연결 성공")
    else:
        fail(f"Source 연결 실패: {r.text[:200]}")

# ──────────────────────────────────────────────────────────
# Step 5: data view 생성
# ──────────────────────────────────────────────────────────
view_id = None
if src_conn:
    step("DataView 생성")
    r = requests.post(f"{BASE}/api/data-views", json={
        "name": f"smoke-employees-{RUN_TS}",
        "connection_profile_id": src_conn["id"],
        "sql_text": "SELECT emp_id, emp_name, dept_id, salary FROM employees_src WHERE is_active = :is_active",
        "default_row_limit": 100,
        "params": [
            {
                "param_name": "is_active",
                "label": "활성 여부",
                "param_type": "BOOLEAN",
                "is_required": False,
                "default_value": "true",
            }
        ],
    })
    if r.status_code in (200, 201):
        view = r.json()
        view_id = view["id"]
        ok(f"생성: {view_id}")
    else:
        fail(f"status={r.status_code}, body={r.text[:200]}")

# ──────────────────────────────────────────────────────────
# Step 6: data view load
# ──────────────────────────────────────────────────────────
if view_id:
    step("DataView load 실행")
    r = requests.post(
        f"{BASE}/api/data-views/{view_id}/load",
        json={"params": {"is_active": "true"}},
    )
    if r.status_code == 200:
        result = r.json()
        ok(f"행 수: {result['row_count']}, 소요: {result['duration_ms']}ms")
        if result["row_count"] > 0:
            ok(f"컬럼: {result['columns']}")
        else:
            fail("반환 행이 0개 — employees_src 테이블 데이터 확인 필요")
    else:
        fail(f"status={r.status_code}, body={r.text[:200]}")

# ──────────────────────────────────────────────────────────
# Step 7: batch job 생성
# ──────────────────────────────────────────────────────────
batch_id = None
if src_conn and tgt_conn:
    step("BatchJob 생성")
    r = requests.post(f"{BASE}/api/batch-jobs", json={
        "name": f"smoke-batch-employees-{RUN_TS}",
        "source_connection_profile_id": src_conn["id"],
        "target_connection_profile_id": tgt_conn["id"],
        "source_sql": (
            "SELECT emp_id, emp_name, dept_id, salary, hire_date, is_active "
            "FROM employees_src"
        ),
        "target_sql": (
            "INSERT INTO employees_dst(emp_id, emp_name, dept_id, salary, hire_date, is_active) "
            "VALUES (:emp_id, :emp_name, :dept_id, :salary, :hire_date, :is_active) "
            "ON CONFLICT (emp_id) DO UPDATE SET "
            "emp_name=EXCLUDED.emp_name, salary=EXCLUDED.salary, synced_at=NOW()"
        ),
        "fetch_size": 100,
        "chunk_size": 50,
    })
    if r.status_code in (200, 201):
        batch = r.json()
        batch_id = batch["id"]
        ok(f"생성: {batch_id}")
    else:
        fail(f"status={r.status_code}, body={r.text[:200]}")

# ──────────────────────────────────────────────────────────
# Step 8: batch manual run
# ──────────────────────────────────────────────────────────
run_id = None
if batch_id:
    step("BatchJob 수동 실행")
    r = requests.post(
        f"{BASE}/api/batch-jobs/{batch_id}/run",
        json={"params": {}, "executed_by": "smoke_test"},
    )
    if r.status_code == 200:
        run = r.json()
        run_id = run["id"]
        ok(f"큐 등록: {run_id}, 상태: {run['status']}")
    else:
        fail(f"status={r.status_code}, body={r.text[:200]}")

# ──────────────────────────────────────────────────────────
# Step 9: worker 처리 완료 polling
# ──────────────────────────────────────────────────────────
if run_id:
    step("Worker 처리 완료 대기 (최대 30초)")
    run_data = poll(f"{BASE}/api/batch-runs/{run_id}", "SUCCESS", timeout=30)
    if run_data:
        ok(f"완료: read={run_data.get('read_count')}, write={run_data.get('write_count')}")
    else:
        # FAILED 상태인지 확인
        r = requests.get(f"{BASE}/api/batch-runs/{run_id}")
        if r.status_code == 200:
            st = r.json().get("status")
            if st == "FAILED":
                fail(f"배치 FAILED: {r.json().get('error_summary')}")
            else:
                fail(f"30초 내 완료되지 않음 (현재 상태: {st})")
        else:
            fail("run 상태 조회 실패")

# ──────────────────────────────────────────────────────────
# Step 10: 대시보드 확인
# ──────────────────────────────────────────────────────────
step("대시보드 요약 확인")
r = requests.get(f"{BASE}/api/dashboard/summary")
if r.status_code == 200:
    summary = r.json()
    ok(f"data_views={summary['total_data_views']}, batch_jobs={summary['total_batch_jobs']}")
else:
    fail(f"status={r.status_code}")

# ──────────────────────────────────────────────────────────
# 최종 결과
# ──────────────────────────────────────────────────────────
print("\n" + "=" * 60)
if FAIL_COUNT == 0:
    print(f"[PASS] 스모크 테스트 통과 ({STEP}개 단계 모두 성공)")
else:
    print(f"[FAIL] {FAIL_COUNT}/{STEP} 단계 실패")
    sys.exit(1)
