# ===================================================
# Dev Batch Proj Makefile
# ===================================================
PYTHON=python
PIP=pip

# ──────────────────────────
# 백엔드
# ──────────────────────────
.PHONY: install-backend
install-backend:
	cd backend && $(PIP) install -e ".[dev]"

.PHONY: migrate
migrate:
	cd backend && alembic upgrade head

.PHONY: api
api:
	cd backend && uvicorn app.main:app --reload --port 8000

.PHONY: worker
worker:
	cd backend && $(PYTHON) -m app.worker.main

.PHONY: scheduler
scheduler:
	cd backend && $(PYTHON) -m app.scheduler.main

.PHONY: test-backend
test-backend:
	cd backend && pytest -q

.PHONY: lint
lint:
	cd backend && ruff check app/

# ──────────────────────────
# 프론트엔드
# ──────────────────────────
.PHONY: install-frontend
install-frontend:
	cd frontend && npm install --no-fund --no-audit

.PHONY: dev-frontend
dev-frontend:
	cd frontend && npm run dev

.PHONY: build-frontend
build-frontend:
	cd frontend && npm run build

.PHONY: test-frontend
test-frontend:
	cd frontend && npm run test:run

# ──────────────────────────
# DB 초기화
# ──────────────────────────
.PHONY: db-setup
db-setup:
	psql -U postgres -f scripts/bootstrap_local_postgres.sql
	psql -U webapp_user -d webapp_source -f scripts/seed_smoke_data.sql
	psql -U webapp_user -d webapp_target -f scripts/seed_target_schema.sql

# ──────────────────────────
# 스모크 테스트
# ──────────────────────────
.PHONY: smoke
smoke:
	$(PYTHON) scripts/smoke_test.py

# ──────────────────────────
# 전체 셋업
# ──────────────────────────
.PHONY: setup
setup: install-backend install-frontend
	@echo "설치 완료. DB 세팅 후 make migrate를 실행하세요."
