import pytest

duckdb = pytest.importorskip("duckdb")

from dash_aggrid_js import ssrm


def test_execute_count_works_on_relations_without_fetchone():
    # DuckDB 2.0 removed fetchone() from relations; the count must not depend on it.
    con = duckdb.connect()
    con.execute("CREATE TABLE t AS SELECT * FROM range(7)")
    assert ssrm._execute_count(con, "SELECT * FROM t") == 7
    assert ssrm._fetch_rows(con, "SELECT 1 AS a") == [{"a": 1}]


def test_relations_are_accepted_as_sources():
    # DuckDB relations expose sql_query(), not sql(); both entry points must take one.
    con = duckdb.connect()
    rel = con.sql("SELECT * FROM range(3) t(x)")
    assert ssrm._ensure_sql(rel) == rel.sql_query()
    assert ssrm._relation_sql(rel) == rel.sql_query()
    assert ssrm._execute_count(con, ssrm._ensure_sql(rel)) == 3
