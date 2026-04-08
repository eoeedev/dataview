-- ================================================================
-- 스모크 테스트용 샘플 데이터
-- webapp_source DB에서 실행한다.
-- 실행: psql -U webapp_user -d webapp_source -f seed_smoke_data.sql
-- ================================================================

-- Source 테이블 생성
CREATE TABLE IF NOT EXISTS employees_src (
    emp_id     SERIAL PRIMARY KEY,
    emp_name   VARCHAR(100) NOT NULL,
    dept_id    INTEGER      NOT NULL,
    salary     NUMERIC(12, 2),
    hire_date  DATE,
    is_active  BOOLEAN DEFAULT TRUE
);

-- Source 샘플 데이터
INSERT INTO employees_src (emp_name, dept_id, salary, hire_date, is_active)
VALUES
    ('김철수', 10, 5000000, '2020-03-01', TRUE),
    ('이영희', 10, 5500000, '2019-07-15', TRUE),
    ('박민준', 20, 4800000, '2021-01-10', TRUE),
    ('최지수', 20, 5200000, '2018-11-20', TRUE),
    ('정다은', 30, 6000000, '2017-05-08', TRUE),
    ('한상우', 30, 5800000, '2022-02-14', FALSE),
    ('오현진', 10, 4500000, '2023-06-01', TRUE),
    ('강미래', 20, 5100000, '2020-09-22', TRUE)
ON CONFLICT (emp_id) DO NOTHING;

\echo '========================================='
\echo 'webapp_source 샘플 데이터 입력 완료'
\echo '  - employees_src: 8건'
\echo '========================================='
