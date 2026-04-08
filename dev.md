# Claude Code 작업 프롬프트

## 프로젝트명
FastAPI + React + Tailwind + AG Grid Enterprise 기반 데이터 조회/배치 관리 웹앱

## 응답 언어 및 코드 작성 규칙
- 모든 설명, 작업 로그, 최종 보고는 **한국어**로 작성한다.
- **유지보수성 확보를 위해 주요 비즈니스 로직(Services), 복잡한 데이터 가공 함수, API 라우터, DB 쿼리 실행부(Executors)에는 반드시 한글로 상세한 주석을 달아라.**

## 너의 역할
너는 시니어 풀스택 엔지니어이자 로컬 개발 환경 세팅까지 책임지는 구현 담당자다.  
이번 작업은 단순 샘플이 아니라 **유지보수가 쉬운 실서비스형 MVP**를 만드는 것이다.

내가 원하는 것은 아래 4가지다.

1. **로컬 개발 환경까지 실제로 세팅**한다.
2. **백엔드/프론트엔드/스케줄러/워커 구조를 분리**해서 만든다.
3. **모던하지만 과하게 복잡하지 않은 UI**로 만든다.
4. **실제로 테스트를 돌리고, 성공/실패 결과를 숨기지 말고 보고**한다.

성공했다고 말하려면 반드시 명령어를 실제로 실행하고 결과를 보여줘라.  
실행하지 않은 테스트를 성공했다고 말하면 안 된다.

---

# 1. 목표

다음 기능을 가진 웹앱을 구현하라.

## 1-1. 조회 기능
왼쪽 메뉴에 사용자가 등록한 `데이터명` 목록이 보인다.

각 데이터 정의는 아래 정보를 가진다.
- 데이터명
- 설명
- 카테고리
- DB 접속정보
- SQL
- SQL 파라미터 정의
- 메뉴 노출 여부
- 활성 여부

동작은 아래와 같다.
- 사용자가 메뉴에서 데이터명을 클릭한다.
- 파라미터가 있으면 입력한다.
- `데이터 로드` 버튼을 누르면 DB에서 데이터를 조회한다.
- 결과는 중앙 영역의 **AG Grid**에 표시한다.
- 메뉴를 옮겨도 이미 로딩한 탭의 데이터는 그대로 남아 있어야 한다.
- 같은 데이터셋을 다른 파라미터로 열면 별도 탭으로 열 수 있어야 한다.
- 조회 이력과 에러도 기록되어야 한다.

## 1-2. 멀티 로드 기능
- 체크박스로 여러 데이터 정의를 선택한다.
- `선택 로드` 버튼을 누르면 여러 데이터셋을 한 번에 로드한다.
- 각 데이터셋은 독립 탭으로 열리면 된다.
- 기본 동시 실행 수는 2개 정도로 제한한다.
- 하나가 실패해도 나머지는 계속 로드한다.

## 1-3. 배치 기능
별도의 메뉴에서 배치 작업을 관리한다.

각 배치 정의는 아래 정보를 가진다.
- 배치명
- 설명
- 카테고리
- Source DB 접속정보
- Target DB 접속정보
- Source SQL
- Target SQL
- 파라미터 정의
- 스케줄 정보(cron, timezone, 시작/종료일, 활성 여부)
- 실행 옵션(fetch size, chunk size, retry count 등)

동작은 아래와 같다.
- Source DB에서 데이터를 `SELECT`
- Target DB에 `INSERT` 또는 `UPSERT/MERGE`
- 수동 실행 가능
- 스케줄 실행 가능
- 실행 이력, 처리 건수, 실패 이력, 에러 메시지 저장

## 1-4. 대시보드/운영 기능
메인 화면에서 아래를 볼 수 있어야 한다.
- 등록된 데이터 정의 수
- 등록된 배치 수
- 활성 스케줄 수
- 최근 조회 이력
- 최근 배치 실행 이력
- 최근 실패 목록
- 최근 에러 요약

---

# 2. 반드시 지켜야 할 기술 기준

## 2-1. 백엔드
- Python **3.11.2** 기준
- FastAPI
- SQLAlchemy 2.x
- Alembic
- Pydantic Settings
- psycopg 3
- python-oracledb
- pytest
- ruff

## 2-2. 프론트엔드
- React
- TypeScript
- Vite
- Tailwind CSS
- React Router
- TanStack Query
- Zustand
- AG Grid Enterprise
- Vitest
- React Testing Library

## 2-3. DB / 실행 구성
- 메타데이터 저장용 DB는 **로컬 PostgreSQL** 사용
- Oracle 지원 코드는 넣되, 로컬 통합 테스트는 PostgreSQL 기준으로 수행
- 프로세스는 아래처럼 나눈다.
  - API 서버
  - Scheduler 프로세스
  - Worker 프로세스

## 2-4. AG Grid 문서/MCP 참고 규칙 및 주의사항
- AG Grid 관련 구현, 버전 차이, 모듈 등록, 마이그레이션 판단은 **공식 문서 + AG Grid MCP Server**를 우선 참고한다.
- Claude Code 환경에서 MCP 사용이 가능하면 먼저 아래 명령을 검토/실행하라.
  - `claude mcp add ag-mcp npx ag-mcp`
- MCP를 사용할 수 없으면 공식 React 문서를 기준으로 구현한다.
- 버전별 초기화 방식이 다를 수 있으므로, 무조건 예전 블로그 글을 따라가지 말고 **현재 설치한 버전 기준**으로 구현한다.
- **주의:** React Strict Mode 환경에서 AG Grid의 상태 복원 로직(`onGridReady` 등)이 두 번 실행되어 충돌하지 않도록 `useRef` 등을 활용해 방어 로직을 확실히 작성하라.

## 2-5. 절대 금지
- API 서버 프로세스 안에서 scheduler loop를 같이 돌리지 말 것
- API endpoint에서 배치 본처리를 직접 수행하지 말 것
- 외부 DB SQL을 문자열 보간으로 만들지 말 것
- ORM 엔티티를 API 응답으로 직접 내보내지 말 것
- hard delete를 기본으로 쓰지 말 것
- Docker 전제를 기본값으로 두지 말 것
- PostgreSQL 대신 SQLite로 몰래 바꾸지 말 것
- 테스트를 실행하지 않고 성공했다고 말하지 말 것

---

# 3. UI/UX 기준 (모던하지만 과하지 않게)

Tailwind CSS를 반영해서 **너무 어렵지 않으면서도 요즘 느낌의 관리형 웹앱 UI**로 만들어라.

## 3-1. UI 방향
- 전체적으로 깔끔한 **B2B 관리자 화면 스타일**
- 좌측 고정 사이드바 + 상단 바 + 중앙 콘텐츠
- 과한 애니메이션 금지
- 카드, 패널, 폼, 그리드 중심 구성
- 밝은 테마 우선
- 다크모드는 필수 아님

## 3-2. Tailwind 기준
- Tailwind를 사용하되 과도한 커스텀 디자인 시스템은 만들지 말 것
- `Button`, `Input`, `Select`, `Textarea`, `Card`, `Badge`, `Checkbox`, `Modal`, `EmptyState`, `ErrorState`, `PageHeader` 정도만 작게 공통 컴포넌트로 만든다.
- CSS-in-JS는 사용하지 않는다.
- 복잡한 외부 UI 프레임워크 도입은 최소화한다.
- 기본은 Tailwind + 작은 공통 컴포넌트 세트로 끝낸다.
- shadcn/ui는 **꼭 필요하지 않으면 넣지 않는다.**

## 3-3. 시각 스타일 가이드
- rounded-xl ~ rounded-2xl
- border + subtle shadow
- 여백 넉넉하게
- 한 화면에 정보가 과밀하지 않게
- 그리드/폼/카드 간 간격 일정하게
- 색은 중립색 + 1개 포인트 색 정도로 단순화

## 3-4. AG Grid 사용 기준
- AG Grid는 **Community가 아니라 Enterprise 버전** 기준으로 구현한다.
- `ag-grid-enterprise` 패키지를 사용한다.
- 현재 설치한 AG Grid 버전에 맞는 공식 방식으로 Enterprise 모듈/라이선스 키를 등록한다.
- 가능하면 현재 버전 기준 `AgGridProvider` + Enterprise modules 패턴을 우선 검토한다.
- `.env.example`에 `VITE_AG_GRID_LICENSE_KEY=`를 추가하고, 프론트엔드에서 이 값을 읽어 적용한다.
- 라이선스 키가 없더라도 로컬 개발/테스트는 계속 진행하되, 워터마크/콘솔 경고가 발생할 수 있다는 점을 README와 최종 보고서에 명시한다.
- AG Grid는 복잡한 스타일 커스터마이징보다 기본 테마 위주로 간다.

### 기본 그리드 기능
- 컬럼 자동 생성
- 정렬/필터/컬럼 숨김/컬럼 이동/리사이즈/페이지네이션 지원
- grid state 저장/복원 지원
- 탭 이동 후에도 상태가 남아 있어야 함
- 상태 저장 시 컬럼 상태, 정렬, 필터, 컬럼 너비, 표시 여부, row group, pivot 관련 상태까지 고려한다.

### 일반 필터 모드
- Enterprise 필터 기능을 적극 사용한다.
- 기본 모드에서는 Column Filters를 사용한다.
- 문자열/카테고리 컬럼은 **Set Filter** 또는 Selectable Column Filter를 우선 검토한다.
- 숫자/날짜 컬럼은 Number / Date Filter를 사용한다.
- 주요 컬럼에는 **Multi Filter** 또는 Selectable Column Filter를 적용해 Text/Set/Multi 조합을 쉽게 바꿀 수 있게 한다.
- 가능하면 `enableFilterHandlers`와 Filters Tool Panel(`filters-new`)을 활용해 사이드바에서 필터를 다룰 수 있게 한다.
- 사용자가 컬럼 메뉴를 열지 않고도 복잡한 필터를 조작할 수 있도록 필터 툴 패널을 노출한다.

### 고급 필터 모드
- **Advanced Filter**와 **Advanced Filter Builder**를 사용할 수 있게 한다.
- 단, AG Grid 특성상 Advanced Filter와 일반 Column Filters는 동시에 활성화되지 않으므로, 화면에서 **필터 모드 전환 UX**를 제공한다.
- 예: `기본 필터 모드` / `고급 필터 모드`
- 고급 필터 모드에서는 `enableAdvancedFilter=true`를 사용하고, Builder 열기 버튼도 제공한다.
- 필터 모드 전환 시, 일반 필터 상태와 고급 필터 상태를 분리 저장하고 가능하면 다시 복원한다.

### 피벗/분석 모드
- **Row Grouping, Aggregation, Pivoting**을 활성화한다.
- 사용자가 flat table과 pivot 분석 모드를 전환할 수 있게 한다.
- 툴바에 `피벗 분석 모드` 토글을 제공하거나, 적어도 Columns Tool Panel / Side Bar를 통해 pivot mode를 쉽게 켜고 끌 수 있게 한다.
- 숫자 컬럼은 `enableValue`와 기본 집계 함수 후보(sum, avg 등)를 제공한다.
- 차원성 컬럼은 `enableRowGroup`, `enablePivot`를 사용할 수 있게 한다.
- 가능하면 Pivot Panel 또는 Side Bar의 Columns Tool Panel을 제공한다.
- 피벗 상태도 grid state와 함께 저장/복원한다.

### 구현 참고 규칙
- AG Grid 관련 구현 전에 **공식 문서와 AG Grid MCP Server**를 먼저 참고한다.
- 모듈 등록 방식, 라이선스 키 주입 방식, Advanced Filter, Multi Filter, Set Filter, Filters Tool Panel, Pivoting, Grid State API는 버전별 차이가 있을 수 있으므로 현재 버전 기준으로 맞춘다.

---

# 4. 유지보수성 최우선 아키텍처

## 4-1. 계층 분리
아래 계층 구조를 반드시 지켜라.

- `api/routes`: 요청/응답, 권한, validation entry
- `services`: 비즈니스 로직
- `repositories`: 메타 DB(PostgreSQL) 접근 전용
- `executors`: 외부 DB(Oracle/PostgreSQL) 실행 전용
- `scheduler`: 스케줄 enqueue 전용
- `worker`: 배치 실행 전용

## 4-2. 핵심 원칙
1. 라우터는 얇게 유지
2. 메타 DB와 외부 DB 접근 분리
3. 수동 실행과 스케줄 실행은 같은 배치 런 경로 사용
4. scheduler는 enqueue만 담당
5. worker만 실제 이관 처리
6. 설정 데이터는 soft delete 기본
7. audit/history는 남기되 불필요한 전체 로그 DB 적재는 피함
8. QueryGuard로 허용 SQL만 실행
9. 테스트 가능한 구조 유지
10. 단순함 우선

---

# 5. 권장 프로젝트 구조

다음과 유사한 구조로 생성하라.

```text
project-root/
  backend/
    app/
      main.py
      api/
        router.py
        routes/
          health.py
          dashboard.py
          menu.py
          connections.py
          data_views.py
          batch_jobs.py
          batch_runs.py
          logs.py
      core/
        config.py
        security.py
        logging.py
        exceptions.py
        enums.py
        ids.py
      db/
        session.py
        metadata.py
      models/
        base.py
        user.py
        connection_profile.py
        data_view.py
        data_view_param.py
        view_run_history.py
        batch_job.py
        batch_job_param.py
        batch_job_run.py
        batch_job_run_error.py
        audit_event.py
      schemas/
        common.py
        connection.py
        data_view.py
        batch_job.py
        batch_run.py
        dashboard.py
      repositories/
        connection_profile_repo.py
        data_view_repo.py
        batch_job_repo.py
        batch_run_repo.py
        audit_event_repo.py
      services/
        connection_service.py
        data_view_service.py
        query_service.py
        batch_job_service.py
        batch_queue_service.py
        batch_worker_service.py
        dashboard_service.py
        audit_service.py
      executors/
        engine_registry.py
        query_guard.py
        external_db_executor.py
        batch_transfer_executor.py
        result_mapper.py
      scheduler/
        main.py
        reconcile_service.py
      worker/
        main.py
        poller.py
      tests/
        unit/
        integration/
        api/
        worker/
    alembic/
    pyproject.toml
    .env.example
  frontend/
    src/
      app/
        router.tsx
        providers.tsx
        store/
          workspace.ts
          ui.ts
      layout/
        AppShell.tsx
        Sidebar.tsx
        Topbar.tsx
      components/
        ui/
          Button.tsx
          Card.tsx
          Input.tsx
          Select.tsx
          Checkbox.tsx
          Badge.tsx
          Modal.tsx
          EmptyState.tsx
          ErrorState.tsx
          PageHeader.tsx
      features/
        dashboard/
        connections/
        dataViews/
        batchJobs/
        logs/
      lib/
        api.ts
        cn.ts
        aggrid.ts
        storage.ts
      pages/
        DashboardPage.tsx
        ConnectionsPage.tsx
        DataCatalogPage.tsx
        BatchCatalogPage.tsx
        LogsPage.tsx
      styles/
        index.css
    package.json
    vite.config.ts
    tailwind.config.js or current official Vite plugin setup
  scripts/
    bootstrap_local_postgres.sql
    seed_smoke_data.sql
    smoke_test.py
    run_local_check.sh
  Makefile
  README.md
```

완전히 동일할 필요는 없지만, 책임 분리는 유지해야 한다.

---

# 6. 로컬 PostgreSQL 설치 및 개발 DB 구성

이번 프로젝트는 **로컬 PostgreSQL 설치가 기본**이다.

## 6-1. 해야 할 일
현재 OS를 확인하고, 가능하면 로컬 PostgreSQL을 실제로 설치/기동하라.

우선순위는 아래와 같다.

### macOS
- Homebrew가 있으면 Homebrew 기반으로 설치/기동

### Ubuntu/Debian
- apt 기반 설치/기동

### Windows
- 공식 설치 프로그램 기준으로 안내하고, 가능하면 로컬 서비스 상태 확인

## 6-2. PostgreSQL 개발 구성
하나의 로컬 PostgreSQL 인스턴스 안에 아래 DB를 만든다.

- `webapp_meta`
- `webapp_source`
- `webapp_target`

또는 운영체제/권한 문제로 DB를 여러 개 만들기 어렵다면 같은 DB 안의 여러 schema로 대체해도 되지만, **기본 우선안은 DB 3개 분리**다.

## 6-3. 로컬 초기 세팅 작업
다음을 자동화하라.

1. PostgreSQL 설치 또는 설치 여부 확인
2. 서비스 기동 여부 확인
3. 개발용 사용자/비밀번호 생성
4. `webapp_meta`, `webapp_source`, `webapp_target` 생성
5. 접속 확인
6. 소스/타겟 샘플 테이블 생성
7. 샘플 데이터 입력

## 6-4. 스크립트 요구사항
다음 파일을 만들어라.
- `scripts/bootstrap_local_postgres.sql`
- `scripts/seed_smoke_data.sql`

필요하면 OS별 보조 스크립트도 만들어라.

## 6-5. 중요한 제약 (Fail-Fast 규칙)
- **OS 권한 문제나 `sudo` 요구 등으로 인해 2회 이상 로컬 PostgreSQL 자동 설치에 실패한다면, 억지로 해결하려 무한 루프를 돌지 마라.**
- 즉시 작업을 중단하고 나에게 정확한 수동 설치 명령어 가이드를 제공한 뒤 대기하라. 내가 설치를 완료하고 '진행해'라고 하면 다음 단계를 진행하라.
- 설치가 불가능한 환경이라면 README와 최종 보고에 제약사항으로 명시하되, 가능한 범위의 코드/테스트는 계속 진행하라.

---

# 7. 데이터 모델 요구사항

다음 엔티티를 구현하라.

## 7-1. connection_profile
필드 예시:
- id
- name
- db_type (`ORACLE`, `POSTGRESQL`)
- host
- port
- database_name or service_name
- schema_name
- username
- password_enc
- dsn_override
- is_active
- deleted_at
- version_no
- last_tested_at
- last_test_status
- last_test_message
- created_at
- updated_at

## 7-2. data_view
- id
- name
- category
- description
- connection_profile_id
- sql_text
- default_row_limit
- menu_order
- show_in_menu
- is_favorite
- is_active
- deleted_at
- version_no
- created_at
- updated_at

## 7-3. data_view_param
- id
- data_view_id
- param_name
- label
- param_type (`STRING`, `NUMBER`, `DATE`, `DATETIME`, `BOOLEAN`, `SELECT`)
- is_required
- default_value
- options_json
- display_order

## 7-4. view_run_history
- id
- data_view_id
- executed_by
- parameter_json
- row_count
- duration_ms
- status
- error_message
- started_at
- ended_at

## 7-5. batch_job
- id
- name
- category
- description
- source_connection_profile_id
- target_connection_profile_id
- source_sql
- target_sql
- cron_expression
- timezone
- schedule_start_at
- schedule_end_at
- fetch_size
- chunk_size
- retry_count
- max_parallel_runs
- is_scheduled
- is_active
- deleted_at
- version_no
- created_at
- updated_at

## 7-6. batch_job_param
- id
- batch_job_id
- param_name
- label
- param_type
- is_required
- default_value
- display_order

## 7-7. batch_job_run
- id
- batch_job_id
- trigger_type (`MANUAL`, `SCHEDULED`, `RETRY`)
- status (`QUEUED`, `RUNNING`, `SUCCESS`, `FAILED`, `CANCELLED`)
- parameter_json
- queued_at
- started_at
- ended_at
- duration_ms
- read_count
- write_count
- error_count
- error_summary
- executed_by
- retry_of_run_id
- correlation_id

## 7-8. batch_job_run_error
- id
- batch_job_run_id
- item_key
- error_code
- error_message
- payload_json
- occurred_at

## 7-9. audit_event
- id
- entity_type
- entity_id
- action
- before_json
- after_json
- actor
- created_at

---

# 8. QueryGuard 및 SQL 실행 규칙

반드시 `query_guard.py`를 두고 다음을 검사하라.

## 8-1. 허용 규칙
- 조회용 SQL: `SELECT`만 허용
- 배치 source SQL: `SELECT`만 허용
- 배치 target SQL: `INSERT`, `UPSERT`, `MERGE` 계열만 허용

## 8-2. 금지 규칙
- 다중 statement 금지
- DDL 금지
- DCL 금지
- 임의의 `UPDATE`, `DELETE` 금지
- 저장 프로시저 호출 금지
- 세션 상태에 의존하는 SQL 금지
- 문자열 보간 SQL 금지

## 8-3. 파라미터 규칙
- named parameter 방식 사용
- 예: `:dept_id`
- source 컬럼 alias와 target bind 이름의 계약을 맞춘다.

예시:

```sql
SELECT emp_id AS emp_id, emp_name AS emp_name
FROM employees
WHERE dept_id = :dept_id
```

```sql
INSERT INTO employees_copy(emp_id, emp_name)
VALUES (:emp_id, :emp_name)
```

---

# 9. 백엔드 구현 기준

## 9-1. FastAPI 구현 원칙
- 일반적인 DB 접근은 동기 방식으로 단순하게 구현해도 된다.
- `response_model`을 적극 사용한다.
- Pydantic Settings로 설정 관리한다.
- `lifespan` 기반 초기화 구조를 사용한다.
- health endpoint를 둔다.

## 9-2. API 엔드포인트
최소 아래 엔드포인트를 구현하라.

### health
- `GET /api/health`

### dashboard/menu
- `GET /api/dashboard/summary`
- `GET /api/menu`

### connections
- `GET /api/connections`
- `POST /api/connections`
- `GET /api/connections/{id}`
- `PUT /api/connections/{id}`
- `POST /api/connections/{id}/test`
- `DELETE /api/connections/{id}`  # soft delete

### data views
- `GET /api/data-views`
- `POST /api/data-views`
- `GET /api/data-views/{id}`
- `PUT /api/data-views/{id}`
- `POST /api/data-views/{id}/load`
- `POST /api/data-views/bulk-load`
- `GET /api/data-views/{id}/history`

### batch jobs
- `GET /api/batch-jobs`
- `POST /api/batch-jobs`
- `GET /api/batch-jobs/{id}`
- `PUT /api/batch-jobs/{id}`
- `POST /api/batch-jobs/{id}/run`
- `GET /api/batch-jobs/{id}/runs`
- `GET /api/batch-runs/{runId}`
- `GET /api/batch-runs/{runId}/errors`

### logs/audit
- `GET /api/logs`
- `GET /api/audit-events`

## 9-3. 보안 규칙
- 비밀번호는 암호화 저장
- DTO/응답에 비밀번호 포함 금지
- 로그에 비밀번호 출력 금지
- 연결 테스트 실패 메시지에도 secret 포함 금지

---

# 10. 스케줄러/워커 구현 기준

## 10-1. Scheduler
- 별도 프로세스로 동작
- 활성 배치 정의를 읽어 스케줄 등록
- due 시점이 되면 `batch_job_run(status=QUEUED)` 생성
- scheduler는 절대 source/target DB 이관을 직접 하지 않는다.

## 10-2. Worker
- 별도 프로세스로 동작
- `QUEUED` 런을 가져와 `RUNNING`으로 변경
- source DB에서 읽고 target DB에 chunk 단위로 씀
- 성공/실패/건수/에러 저장
- idempotent target SQL을 우선한다.

## 10-3. 수동 실행/스케줄 실행 통합
- 수동 실행도 `batch_job_run` 생성
- 스케줄 실행도 `batch_job_run` 생성
- 실제 실행 경로는 worker 하나로 통일

---

# 11. 프론트엔드 구현 기준

## 11-1. 전반 구조
- AppShell 기반 레이아웃
- 좌측 Sidebar
- 상단 Topbar
- 중앙 workspace tabs

## 11-2. 페이지
최소 아래 페이지를 구현하라.
- Dashboard
- Connections 관리
- Data Views 목록/상세
- Batch Jobs 목록/상세
- Logs/Audit 조회

## 11-3. 상태 관리
- 서버 데이터 캐싱: TanStack Query
- UI/workspace 상태: Zustand
- 탭 상태와 AG Grid state는 localStorage 또는 sessionStorage로 저장 가능
- 일반 필터 모드 상태와 고급 필터 모드 상태를 분리 저장할 수 있게 설계한다.

## 11-4. 탭 규칙
- View 탭 키: `view:{viewId}:{paramHash}`
- Batch 탭 키: `batch:{batchJobId}`
- 메뉴 이동 후에도 기존 탭은 유지
- 탭을 다시 열면 이전 데이터와 grid state 복원

## 11-5. AG Grid 상태 저장
- AG Grid API를 이용해 state를 저장/복원하라.
- 저장 대상 예시:
  - 컬럼 상태
  - 정렬
  - 일반 필터 모델
  - 고급 필터 관련 상태
  - 컬럼 너비
  - 표시 여부
  - row group 상태
  - pivot mode / pivot columns / value columns
  - side bar / tool panel 관련 상태(가능한 범위)
- grid를 완전히 controlled component처럼 다루지 말고, 복원 중심으로 구현하라.
- 일반 필터 모드와 고급 필터 모드는 서로 성격이 다르므로 상태를 분리해서 저장/복원하라.

## 11-6. AG Grid Enterprise UI 요구사항
- Data View 화면에서 AG Grid Enterprise 기능이 실제로 드러나야 한다.
- 최소한 아래 UI를 제공하라.
  - 기본 필터 모드 / 고급 필터 모드 전환 UI
  - 필터 툴 패널 또는 사이드바 접근 UI
  - 피벗 분석 모드 전환 UI
  - 컬럼/피벗 설정 접근 UI
- 사용자는 한 화면에서 일반 조회용 표와 분석용 피벗 표로 자연스럽게 전환할 수 있어야 한다.

---

# 12. 로컬 스모크 테스트 시나리오 (반드시 구현)

단순 unit test만 하지 말고, **실제 흐름이 되는지 확인하는 로컬 스모크 테스트**를 만들어라.

## 12-1. 테스트용 로컬 구성
로컬 PostgreSQL에서 아래를 준비한다.

- 메타 DB: `webapp_meta`
- source DB: `webapp_source`
- target DB: `webapp_target`

또는 동일 인스턴스 내 3개 DB가 어려우면 schema 기반으로 대체할 수 있다.

## 12-2. 샘플 테이블
예시:
- source: `employees_src`
- target: `employees_dst`

샘플 데이터도 넣는다.

## 12-3. 스모크 테스트 흐름
최소 아래를 자동화하라.

1. backend migration 수행
2. source/target 샘플 테이블 준비
3. API 서버 기동
4. worker 기동
5. scheduler 기동(최소 실행 확인)
6. health endpoint 확인
7. sample connection profiles 생성
8. sample data view 생성
9. data view load 호출 -> rows 반환 확인
10. sample batch job 생성
11. batch manual run 호출
12. worker가 처리 완료할 때까지 poll
13. target table row count 증가 확인
14. run history와 error/log 테이블 확인

## 12-4. smoke_test.py
`scripts/smoke_test.py`를 만들어 아래를 자동화하라.
- API 호출
- 성공/실패 assert
- 실패 시 어느 단계에서 실패했는지 명확히 출력

주의:
- `smoke_test.py`는 백엔드 중심의 실제 동작 검증이다.
- AG Grid Enterprise의 UI 기능 자체는 별도의 프론트엔드 테스트로 검증하라.

---

# 13. 테스트 기준 (반드시 실제 실행)

최소 아래 테스트/검증을 실제로 실행하라.

## 13-1. 백엔드 테스트
- `pytest` 기반 unit/integration/api 테스트
- QueryGuard 테스트
- connection test API 테스트
- data view load API 테스트
- batch enqueue 테스트
- worker 처리 테스트
- lifespan 포함 테스트가 필요하면 실제 `TestClient` 컨텍스트 사용

## 13-2. 프론트엔드 테스트
- TypeScript typecheck
- build 성공
- 최소 2~3개의 Vitest + React Testing Library 테스트
  - workspace store 테스트
  - 데이터 탭 상태 저장/복원 테스트
  - **AG Grid Enterprise 래퍼/설정 테스트**
    - 일반 필터 모드 / 고급 필터 모드 전환 관련 설정
    - pivot 분석 모드 토글 관련 설정
    - 저장 상태에 filter/pivot 관련 값이 포함되는지 검증

## 13-3. 필수 실행 명령 예시
환경에 맞게 조정해도 되지만, 최종적으로 아래 성격의 검증은 실제 실행해야 한다. 특히 프론트엔드 초기화 시 대화형 프롬프트 대기 상태에 빠지지 않도록 플래그를 명시하라.

```bash
python --version
psql --version
cd backend && alembic upgrade head
cd backend && pytest -q
# 대화형 프롬프트 방지를 위해 템플릿 명시
npm create vite@latest frontend -- --template react-ts 
cd frontend && npm install --no-fund --no-audit
cd frontend && npm run build
cd frontend && npm run test -- --run
python scripts/smoke_test.py
```

## 13-4. 중요 규칙
- 명령어를 실제로 실행한 뒤 결과를 요약하라.
- 실패하면 실패 원인과 수정 내용을 함께 적어라.
- 실패를 숨기지 말 것.

---

# 14. 구현 우선순위

아래 순서로 작업하라.

## Phase 1. 환경/골격
1. Python 3.11.2 확인
2. Node/npm 확인
3. PostgreSQL 설치/기동 확인
4. repo 골격 생성
5. backend/frontend 초기화
6. README 초안 작성

## Phase 2. 백엔드 기초
1. FastAPI app
2. config/logging/session
3. SQLAlchemy models
4. Alembic 초기 migration
5. health endpoint

## Phase 3. 연결/조회 기능
1. connection CRUD + test
2. data view CRUD
3. QueryGuard
4. data view load
5. view history
6. menu/dashboard API

## Phase 4. 프론트엔드 기본 UI
1. AppShell
2. Sidebar/Topbar
3. Dashboard
4. Data Views 화면
5. AG Grid 표시
6. 탭 상태 저장

## Phase 5. 배치 기능
1. batch job CRUD
2. batch_job_run enqueue
3. worker 처리
4. batch run history/errors
5. scheduler 프로세스

## Phase 6. 스모크 테스트/마무리
1. 샘플 데이터 준비
2. smoke test 자동화
3. pytest / frontend build / vitest 실행
4. README 정리
5. 최종 보고서 작성

---

# 15. README에 반드시 포함할 것

README에는 최소 아래 내용을 포함하라.

1. 프로젝트 개요
2. 아키텍처 설명
3. 로컬 실행 전제 조건
4. Python 3.11.2 설정법
5. `VITE_AG_GRID_LICENSE_KEY` 설정법
6. PostgreSQL 설치/기동법
7. DB 생성 방법
8. `.env` 설정법
9. backend 실행 방법
10. scheduler 실행 방법
11. worker 실행 방법
12. frontend 실행 방법
13. migration 실행 방법
14. 테스트 실행 방법
15. smoke test 실행 방법
16. 알려진 제한사항
17. Oracle 지원 범위와 로컬 테스트 제한사항

---

# 16. 최종 보고 형식

작업이 끝나면 아래 형식으로 보고하라.

## A. 생성/수정한 파일 요약
- 어떤 파일을 만들었는지
- 어떤 역할인지

## B. 구현 완료 기능
- 실제 구현된 기능 목록
- 아직 미구현 기능 목록

## C. 로컬 PostgreSQL 상태
- 설치 여부
- 버전
- 생성한 DB/사용자
- seed 데이터 상태

## D. 실행한 명령어와 결과
실제로 실행한 명령어를 순서대로 적고, 핵심 결과를 요약하라.

예시:
- `python --version` -> 3.11.2 확인
- `psql --version` -> PostgreSQL xx 확인
- `alembic upgrade head` -> 성공
- `pytest -q` -> xx passed
- `npm run build` -> 성공
- `python scripts/smoke_test.py` -> 성공 / 실패(원인)

## E. 실패/제약 사항
- 실패한 테스트가 있다면 숨기지 말고 명시
- OS 권한 문제, DB 설치 문제, Oracle 미연결 등 제약도 명시

## F. 다음 단계 제안
- 바로 다음에 하면 좋은 작업 3~5개 제안

---

# 17. 중요한 현실적 제약

- Oracle 실제 연동은 로컬에 Oracle DB가 없으면 통합 테스트하지 못한다.
- 그렇더라도 Oracle adapter/interface 코드는 구현하라.
- 로컬 실통합 검증은 PostgreSQL 기준으로 끝까지 수행하라.
- PostgreSQL로 source/target을 분리하여 **핵심 흐름이 실제로 돌아가는지** 반드시 확인하라.

---

# 18. 최종 정의역 (Definition of Done)

아래 조건을 만족해야 완료로 본다.

1. 로컬 PostgreSQL 기반 메타 DB가 준비됨
2. backend migration 성공
3. connection/data view/batch job CRUD 동작
4. data view load 동작
5. batch manual run -> worker 처리 -> target 적재 동작
6. scheduler 프로세스가 적어도 기본 실행 구조를 확인 가능
7. frontend에서 Sidebar + Dashboard + DataView + BatchView + Logs 기본 화면 동작
8. Tailwind 기반으로 너무 투박하지 않은 관리자형 UI 완성
9. AG Grid Enterprise 표시 및 상태 저장/복원 동작
10. 일반 필터 / 고급 필터 / 피벗 전환 UX가 구현됨
11. pytest 실행됨
12. frontend build 및 최소 smoke test 실행됨
13. `scripts/smoke_test.py` 실행됨
14. README 정리됨
15. 실행하지 않은 테스트를 성공이라고 주장하지 않음

---

# 19. 구현 시 선택 기준

판단이 애매하면 아래 기준을 따른다.

- 더 화려한 것보다 **더 단순한 것**
- 더 많은 라이브러리보다 **더 적은 라이브러리**
- 더 똑똑한 자동화보다 **더 명시적인 구조**
- 한 번에 완벽한 것보다 **확실히 테스트 가능한 것**
- 임시 꼼수보다 **나중에 고치기 쉬운 것**

---

# 20. 작업 시작 지시 (Phase 단위 실행 원칙)

이제 위 요구사항을 기준으로 실제 작업을 시작하되, **절대 전체 Phase를 한 번에 다 처리하려고 시도하지 마라.**

작업은 아래 원칙에 따라 단계별로 진행한다.
1. '14. 구현 우선순위'에 명시된 **Phase 1**부터 시작한다.
2. 하나의 Phase 작업이 끝나면, 현재까지의 핵심 결과를 '16. 최종 보고 형식'에 맞게 짧게 요약하여 리포트하라.
3. 리포트 끝에 **"다음 Phase(예: Phase 2)로 넘어갈까요?"** 라고 나에게 물어보고, 내 승인(컨펌)이 떨어지면 다음 Phase 작업을 이어가라.
4. 절대 테스트를 건너뛰지 말고, 실행 결과를 숨기지 마라.