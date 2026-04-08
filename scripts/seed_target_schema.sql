-- ================================================================
-- Target DB 테이블 생성 스크립트
-- webapp_target DB에서 실행한다.
-- 실행: psql -U webapp_user -d webapp_target -f seed_target_schema.sql
-- ================================================================

CREATE TABLE IF NOT EXISTS employees_dst (
    emp_id     INTEGER PRIMARY KEY,
    emp_name   VARCHAR(100) NOT NULL,
    dept_id    INTEGER,
    salary     NUMERIC(12, 2),
    hire_date  DATE,
    is_active  BOOLEAN DEFAULT TRUE,
    synced_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

\echo '========================================='
\echo 'webapp_target 테이블 생성 완료'
\echo '  - employees_dst'
\echo '========================================='
