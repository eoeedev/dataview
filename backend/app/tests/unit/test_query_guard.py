"""
QueryGuard 단위 테스트.
허용/금지 규칙을 케이스별로 검증한다.
"""
import pytest

from app.core.exceptions import QueryGuardError
from app.executors.query_guard import validate_select_sql, validate_target_sql


class TestValidateSelectSql:
    def test_단순_select_허용(self):
        validate_select_sql("SELECT * FROM employees")

    def test_with_select_허용(self):
        validate_select_sql("WITH cte AS (SELECT 1) SELECT * FROM cte")

    def test_named_param_허용(self):
        validate_select_sql("SELECT * FROM employees WHERE dept_id = :dept_id")

    def test_insert_거부(self):
        with pytest.raises(QueryGuardError):
            validate_select_sql("INSERT INTO t VALUES (1)")

    def test_update_거부(self):
        with pytest.raises(QueryGuardError):
            validate_select_sql("UPDATE t SET col=1")

    def test_delete_거부(self):
        with pytest.raises(QueryGuardError):
            validate_select_sql("DELETE FROM t")

    def test_drop_거부(self):
        with pytest.raises(QueryGuardError):
            validate_select_sql("DROP TABLE employees")

    def test_ddl_create_거부(self):
        with pytest.raises(QueryGuardError):
            validate_select_sql("CREATE TABLE t (id INT)")

    def test_다중_statement_거부(self):
        with pytest.raises(QueryGuardError):
            validate_select_sql("SELECT 1; SELECT 2")

    def test_주석_제거_후_검증(self):
        # 주석 뒤에 SELECT가 있으면 통과
        validate_select_sql("-- 사원 조회\nSELECT * FROM employees")

    def test_퍼센트_보간_거부(self):
        # %s 리터럴이 그대로 포함된 SQL — 문자열 보간으로 감지해야 함
        with pytest.raises(QueryGuardError):
            validate_select_sql("SELECT * FROM employees WHERE name = %(name)s")


class TestValidateTargetSql:
    def test_insert_허용(self):
        validate_target_sql(
            "INSERT INTO employees_copy(id, name) VALUES (:id, :name)"
        )

    def test_upsert_허용(self):
        validate_target_sql(
            "INSERT INTO t(id) VALUES (:id) ON CONFLICT (id) DO UPDATE SET name=:name"
        )

    def test_merge_허용(self):
        validate_target_sql(
            "MERGE INTO t USING s ON t.id = s.id WHEN MATCHED THEN UPDATE SET name = s.name"
        )

    def test_select_거부(self):
        with pytest.raises(QueryGuardError):
            validate_target_sql("SELECT * FROM t")

    def test_update_거부(self):
        with pytest.raises(QueryGuardError):
            validate_target_sql("UPDATE t SET col=1")

    def test_delete_거부(self):
        with pytest.raises(QueryGuardError):
            validate_target_sql("DELETE FROM t WHERE id=1")

    def test_drop_거부(self):
        with pytest.raises(QueryGuardError):
            validate_target_sql("DROP TABLE t")

    def test_다중_statement_거부(self):
        with pytest.raises(QueryGuardError):
            validate_target_sql("INSERT INTO t VALUES (1); DELETE FROM t")
