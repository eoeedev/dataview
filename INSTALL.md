# Dev Batch Proj — 설치 가이드

> Windows 10/11 기준. macOS/Linux도 동일한 순서로 진행하되 패키지 설치 명령만 다릅니다.

---

## 1. 사전 요구사항

| 소프트웨어 | 최소 버전 | 확인 명령 |
|-----------|---------|---------|
| Python | 3.11 이상 | `python --version` |
| Node.js | 18 이상 | `node --version` |
| PostgreSQL | 14 이상 | `psql --version` |

### 1-1. Python 설치
- https://www.python.org/downloads/ 에서 **3.11** 이상 설치
- 설치 시 **"Add Python to PATH"** 체크 필수

### 1-2. Node.js 설치
- https://nodejs.org/ 에서 **LTS** 버전 설치

### 1-3. PostgreSQL 설치 (Windows)
```powershell
winget install PostgreSQL.PostgreSQL.17
```
또는 https://www.postgresql.org/download/windows/ 에서 설치
- 설치 중 슈퍼유저(`postgres`) 비밀번호 기억해 둘 것

---

## 2. 프로젝트 복사

USB 또는 네트워크로 프로젝트 폴더를 새 PC에 복사합니다.

```
dev-batch-proj/
├── backend/
├── frontend/
├── scripts/
└── INSTALL.md  ← 지금 이 파일
```

---

## 3. PostgreSQL 데이터베이스 초기 설정

PostgreSQL이 설치된 후 **한 번만** 실행합니다.

```bash
# psql에 superuser로 접속
psql -U postgres

# 아래 SQL 실행 (또는 scripts/bootstrap_local_postgres.sql 파일 실행)
```

또는 스크립트로 한 번에 실행:
```bash
psql -U postgres -f scripts/bootstrap_local_postgres.sql
```

`scripts/bootstrap_local_postgres.sql` 내용이 없는 경우 아래 SQL을 직접 실행:
```sql
-- 앱 전용 사용자 생성
CREATE USER webapp_user WITH PASSWORD 'webapp_pass';

-- 메타 DB (앱 설정/이력 저장용)
CREATE DATABASE webapp_meta OWNER webapp_user;
GRANT ALL PRIVILEGES ON DATABASE webapp_meta TO webapp_user;

-- 소스 DB (데이터 읽기용 - 테스트용)
CREATE DATABASE webapp_source OWNER webapp_user;
GRANT ALL PRIVILEGES ON DATABASE webapp_source TO webapp_user;

-- 타겟 DB (데이터 쓰기용 - 테스트용)
CREATE DATABASE webapp_target OWNER webapp_user;
GRANT ALL PRIVILEGES ON DATABASE webapp_target TO webapp_user;
```

---

## 4. 백엔드 설정

### 4-1. 가상환경 생성 및 패키지 설치

```bash
cd dev-batch-proj/backend

# 가상환경 생성
python -m venv .venv

# 가상환경 활성화
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 패키지 설치 (두 가지 방법 중 하나 선택)
pip install -r requirements.txt
# 또는 pyproject.toml 기반 설치
pip install -e .
```

### 4-2. 환경 변수 설정

`backend/.env` 파일을 확인하고 DB 접속 정보를 환경에 맞게 수정합니다.

```bash
# backend/.env
META_DB_URL=postgresql+psycopg://webapp_user:webapp_pass@localhost:5432/webapp_meta

APP_ENV=development
APP_SECRET_KEY=change-me-in-production-at-least-32-chars!!
LOG_LEVEL=INFO

WORKER_POLL_INTERVAL_SECONDS=5
WORKER_MAX_PARALLEL_JOBS=4
SCHEDULER_INTERVAL_SECONDS=30
```

> PostgreSQL이 다른 호스트에 있거나 포트가 다르면 `META_DB_URL`의 `localhost:5432` 부분을 수정하세요.

### 4-3. DB 마이그레이션 (테이블 생성)

```bash
# backend 디렉토리에서 실행
cd dev-batch-proj/backend
alembic upgrade head
```

성공 시 출력 예시:
```
INFO  [alembic.runtime.migration] Running upgrade  -> cd1f4f6f9515, initial_schema
```

### 4-4. 샘플 데이터 삽입 (테스트용, 선택)

```bash
# 소스 테이블 스키마 + 샘플 데이터
psql -U webapp_user -d webapp_source -f scripts/seed_smoke_data.sql

# 타겟 테이블 스키마
psql -U webapp_user -d webapp_target -f scripts/seed_target_schema.sql
```

---

## 5. 프론트엔드 설정

```bash
cd dev-batch-proj/frontend

# 패키지 설치
npm install

# (선택) API 서버 주소가 다른 경우 vite.config.ts의 proxy 설정 수정
# proxy.target: 'http://localhost:8000' → 실제 API 서버 주소
```

---

## 6. 실행

터미널을 **3개** 열어 각각 실행합니다.

### 터미널 1 — API 서버
```bash
cd dev-batch-proj/backend
# 가상환경 활성화
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS/Linux

uvicorn app.main:app --reload --port 8000
```

### 터미널 2 — 배치 워커 (큐 처리)
```bash
cd dev-batch-proj/backend
.venv\Scripts\activate

python -m app.worker.main
```

### 터미널 3 — 프론트엔드 개발 서버
```bash
cd dev-batch-proj/frontend
npm run dev
```

브라우저에서 출력된 주소(기본 `http://localhost:5173`)로 접속합니다.

---

## 7. 정상 동작 확인

```bash
# API 헬스 체크
curl http://localhost:8000/api/health
# 응답: {"status":"ok","db":"ok"}

# 자동 스모크 테스트 (샘플 데이터 있을 때)
cd dev-batch-proj
python scripts/smoke_test.py
# 결과: [PASS] 스모크 테스트 통과 (10개 단계 모두 성공)
```

---

## 8. 자주 발생하는 문제

### PostgreSQL 접속 오류
```
connection refused / password authentication failed
```
- PostgreSQL 서비스가 실행 중인지 확인: `services.msc` → `postgresql-x64-17` 시작
- `.env`의 `META_DB_URL` 사용자/비밀번호/DB명 확인

### alembic upgrade 오류
```
FATAL: database "webapp_meta" does not exist
```
→ 3단계(DB 초기 설정)를 먼저 실행하세요.

### 프론트엔드 API 연결 안 됨 (CORS)
```
Access to XMLHttpRequest blocked by CORS
```
→ `backend/app/main.py`의 `allow_origins`에 프론트엔드 포트가 포함되어 있는지 확인.  
현재는 `["*"]`(모든 출처 허용)으로 설정되어 있어 개발 환경에서는 문제없습니다.

### npm install 오류 (AG Grid Enterprise)
AG Grid Enterprise는 상용 라이센스 패키지입니다.  
`node_modules`가 이미 있는 경우 폴더째 복사하면 `npm install` 없이 사용 가능합니다.

---

## 9. Makefile 단축 명령 (선택)

`make` 가 설치된 환경에서 사용 가능합니다.

```bash
make install-backend    # 백엔드 패키지 설치
make migrate            # DB 마이그레이션
make api                # API 서버 실행
make worker             # 워커 실행
make install-frontend   # 프론트엔드 패키지 설치
make dev-frontend       # 프론트엔드 개발 서버 실행
make test-backend       # 백엔드 테스트 실행
```
