# Dev Batch Proj

FastAPI + React + Tailwind + AG Grid Enterprise 기반 데이터 조회/배치 관리 웹앱

## 기술 스택

| 영역 | 기술 |
|---|---|
| 백엔드 | Python 3.11, FastAPI, SQLAlchemy 2.x, Alembic, psycopg 3 |
| 프론트엔드 | React 18, TypeScript, Vite, Tailwind CSS, AG Grid Enterprise |
| 상태관리 | Zustand, TanStack Query |
| DB | PostgreSQL (메타/소스/타겟) |
| 테스트 | pytest, Vitest, React Testing Library |

## 프로세스 구조

```
API 서버 (uvicorn)
  └── app.main:app

Scheduler 프로세스 (별도)
  └── app.scheduler.main

Worker 프로세스 (별도)
  └── app.worker.main
```

## 로컬 개발 환경 세팅

### 1. 필수 설치

- **Python 3.11+**: https://www.python.org/downloads/
- **Node.js LTS**: https://nodejs.org/en/download
- **PostgreSQL 17**: https://www.postgresql.org/download/windows/

### 2. DB 초기화

```bash
# PostgreSQL superuser로 실행
psql -U postgres -f scripts/bootstrap_local_postgres.sql

# 샘플 데이터 입력
psql -U webapp_user -d webapp_source -f scripts/seed_smoke_data.sql
psql -U webapp_user -d webapp_target -f scripts/seed_target_schema.sql
```

### 3. 백엔드 설치 및 마이그레이션

```bash
cd backend
pip install -e ".[dev]"
cp .env.example .env  # 필요시 수정
alembic upgrade head
```

### 4. 프론트엔드 설치

```bash
cd frontend
npm install --no-fund --no-audit
cp .env.example .env
```

### 5. 서버 기동

터미널 3개를 열어 각각 실행:

```bash
# 터미널 1 - API 서버
cd backend && uvicorn app.main:app --reload --port 8000

# 터미널 2 - 워커
cd backend && python -m app.worker.main

# 터미널 3 - 스케줄러
cd backend && python -m app.scheduler.main
```

```bash
# 터미널 4 - 프론트엔드
cd frontend && npm run dev
```

브라우저에서 http://localhost:5173 접속

### 6. 테스트 실행

```bash
# 백엔드 단위 테스트
cd backend && pytest -q

# 프론트엔드 테스트
cd frontend && npm run test:run

# 스모크 테스트 (API 서버 + 워커 실행 중)
python scripts/smoke_test.py
```

## AG Grid Enterprise 라이선스

AG Grid Enterprise 라이선스 키가 없으면 개발 환경에서 워터마크가 표시됩니다.
실제 동작은 정상적으로 이루어지며, 라이선스는 다음 파일에 설정합니다:

```
frontend/.env
VITE_AG_GRID_LICENSE_KEY=your-license-key-here
```

## 환경 변수

### 백엔드 (`backend/.env`)

| 변수 | 기본값 | 설명 |
|---|---|---|
| META_DB_URL | postgresql+psycopg://webapp_user:webapp_pass@localhost:5432/webapp_meta | 메타 DB URL |
| APP_SECRET_KEY | (변경 필요) | 비밀번호 암호화 키 |
| LOG_LEVEL | INFO | 로그 레벨 |

### 프론트엔드 (`frontend/.env`)

| 변수 | 기본값 | 설명 |
|---|---|---|
| VITE_API_BASE_URL | http://localhost:8000 | API 서버 URL |
| VITE_AG_GRID_LICENSE_KEY | (비어있음) | AG Grid 라이선스 |

## 제약사항 및 알려진 이슈

- **Oracle 지원**: `python-oracledb` 패키지가 포함되어 있으나, 로컬 테스트는 PostgreSQL 기준으로만 수행됨
- **AG Grid 라이선스**: 키 없이 실행 시 콘솔 경고 및 워터마크 표시 (기능은 정상)
- **Windows 환경**: bash 기반 스크립트 일부는 Git Bash 또는 WSL에서 실행 필요
