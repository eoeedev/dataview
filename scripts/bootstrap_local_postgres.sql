-- ================================================================
-- 로컬 PostgreSQL 초기 세팅 스크립트
-- PostgreSQL superuser(postgres)로 실행한다.
-- 실행: psql -U postgres -f bootstrap_local_postgres.sql
-- ================================================================

-- 개발용 사용자 생성
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'webapp_user') THEN
    CREATE ROLE webapp_user WITH LOGIN PASSWORD 'webapp_pass';
  END IF;
END
$$;

-- 데이터베이스 생성 (이미 존재하면 건너뜀)
SELECT 'CREATE DATABASE webapp_meta OWNER webapp_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'webapp_meta')\gexec

SELECT 'CREATE DATABASE webapp_source OWNER webapp_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'webapp_source')\gexec

SELECT 'CREATE DATABASE webapp_target OWNER webapp_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'webapp_target')\gexec

-- 권한 부여
GRANT ALL PRIVILEGES ON DATABASE webapp_meta TO webapp_user;
GRANT ALL PRIVILEGES ON DATABASE webapp_source TO webapp_user;
GRANT ALL PRIVILEGES ON DATABASE webapp_target TO webapp_user;

\echo '================================================================'
\echo '로컬 PostgreSQL 초기 세팅 완료'
\echo '  - 사용자: webapp_user / webapp_pass'
\echo '  - DB: webapp_meta, webapp_source, webapp_target'
\echo '================================================================'
