import os
from unittest import mock

import pytest

from app import main
from app.db import connect
from app.main import app, build_archive_command, fetch_statements, resolve_statement_path


def test_sql_injection_payload_returns_no_extra_rows():
    db = connect()
    db.execute("INSERT INTO statements VALUES (1, 'acc-1', '2026-10')")
    db.execute("INSERT INTO statements VALUES (2, 'acc-2', '2026-11')")
    assert fetch_statements(db, "' OR '1'='1") == []
    assert fetch_statements(db, "acc-1") == [(1, "2026-10")]


def test_sql_helper_uses_bound_parameters():
    payload = "' OR '1'='1"
    fake = mock.MagicMock()
    fetch_statements(fake, payload)
    sql, params = fake.execute.call_args.args
    assert payload not in sql
    assert "?" in sql
    assert params == (payload,)


def test_sql_injection_via_endpoint_returns_no_rows():
    main.conn.execute("INSERT INTO statements VALUES (9, 'acc-9', '2026-09')")
    resp = app.test_client().get("/statements", query_string={"account_id": "' OR '1'='1"})
    assert resp.get_json() == []


@pytest.mark.parametrize(
    "name",
    ["../etc/passwd", "../../etc/passwd", "a/../../secret", "/etc/passwd", "", "..", "."],
)
def test_path_outside_base_is_rejected(tmp_path, name):
    assert resolve_statement_path(name, str(tmp_path)) is None


def test_symlink_escaping_base_is_rejected(tmp_path):
    base = tmp_path / "base"
    base.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("x")
    (base / "link.txt").symlink_to(outside)
    assert resolve_statement_path("link.txt", str(base)) is None


def test_path_inside_base_is_allowed(tmp_path):
    (tmp_path / "2026-10.pdf").write_text("pdf")
    assert resolve_statement_path("2026-10.pdf", str(tmp_path)) == os.path.realpath(
        tmp_path / "2026-10.pdf"
    )


def test_download_endpoint(tmp_path, monkeypatch):
    (tmp_path / "s.txt").write_text("hello")
    monkeypatch.setattr(main, "STATEMENTS_DIR", str(tmp_path))
    client = app.test_client()
    assert client.get("/statements/download?name=s.txt").data == b"hello"
    assert client.get("/statements/download?name=../etc/passwd").status_code == 400
    assert client.get("/statements/download?name=/etc/passwd").status_code == 400


@pytest.mark.parametrize(
    "period",
    ["2026-10; rm -rf /", "; rm -rf /", "2026-10 && id", "$(id)", "`id`", "-rf", "--to-command=id", "2026-13", ""],
)
def test_command_metacharacters_are_rejected(period):
    assert build_archive_command(period) is None


def test_valid_period_is_passed_as_list_argument():
    assert build_archive_command("2026-10") == ["tar", "-czf", main.ARCHIVE_PATH, "--", "2026-10"]


def test_archive_endpoint_never_uses_shell():
    with mock.patch.object(main.subprocess, "run") as run:
        run.return_value.returncode = 0
        client = app.test_client()
        assert client.get("/statements/archive", query_string={"period": "; rm -rf /"}).status_code == 400
        run.assert_not_called()
        assert client.get("/statements/archive?period=2026-10").get_json() == {"code": 0}
        args, kwargs = run.call_args
        assert args[0] == ["tar", "-czf", main.ARCHIVE_PATH, "--", "2026-10"]
        assert kwargs.get("shell") is False
