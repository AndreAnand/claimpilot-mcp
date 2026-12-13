"""Policy-as-code for the warehouse connector.

The security team approves toolbox/tools.yaml. These tests enforce the rules they approved,
so a future change cannot quietly add a write query or string-built SQL.
"""
import re
from pathlib import Path

import yaml

DOCS = list(yaml.safe_load_all((Path(__file__).parents[1] / "toolbox" / "tools.yaml").read_text()))
TOOLS = [d for d in DOCS if d["kind"] == "tool"]
SOURCES = [d for d in DOCS if d["kind"] == "source"]


def test_single_source_uses_read_only_role_from_env():
    assert len(SOURCES) == 1
    assert SOURCES[0]["user"] == "${WAREHOUSE_RO_USER}"
    assert SOURCES[0]["password"] == "${WAREHOUSE_RO_PASSWORD}"      # never a literal secret


def test_only_curated_sql_tools():
    assert {t["type"] for t in TOOLS} == {"postgres-sql"}          # no execute-sql style tools
    assert len(TOOLS) <= 5                                          # small, reviewable surface


def test_every_statement_is_a_bounded_select_on_marts():
    for t in TOOLS:
        sql = " ".join(t["statement"].split()).lower()
        assert sql.startswith("select "), t["name"]
        assert not re.search(r"\b(insert|update|delete|drop|alter|grant|truncate|create)\b", sql), t["name"]
        assert re.search(r"\bfrom marts\.", sql), t["name"]
        assert "where" in sql or "limit" in sql, t["name"]


def test_parameters_are_bound_not_concatenated():
    for t in TOOLS:
        n = len(t.get("parameters", []))
        assert set(re.findall(r"\$(\d+)", t["statement"])) == {str(i) for i in range(1, n + 1)}, t["name"]
        assert "||" not in t["statement"], t["name"]


def test_every_tool_is_described_for_the_model():
    for t in TOOLS:
        assert len(t["description"].split()) >= 12, t["name"]
        assert all(p.get("description") for p in t.get("parameters", [])), t["name"]
