"""Statements service (demo)."""

import os
import subprocess

from flask import Flask, abort, jsonify, request, send_file

from app.db import connect

app = Flask(__name__)
conn = connect()
STATEMENTS_DIR = os.environ.get("STATEMENTS_DIR", "/srv/statements")
ARCHIVE_PATH = "/tmp/archive.tgz"
# Archivable periods (YYYY-MM). Commands only ever receive values from this allowlist.
ALLOWED_PERIODS = {
    f"{year:04d}-{month:02d}": f"{year:04d}-{month:02d}"
    for year in range(2000, 2100)
    for month in range(1, 13)
}


def fetch_statements(connection, account_id):
    return connection.execute(
        "SELECT id, period FROM statements WHERE account_id = ?", (account_id,)
    ).fetchall()


def resolve_statement_path(name, base_dir=None):
    base = os.path.realpath(base_dir if base_dir is not None else STATEMENTS_DIR)
    if not name or os.path.isabs(name):
        return None
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(base + os.sep):
        return None
    return path


def build_archive_command(period):
    allowed = ALLOWED_PERIODS.get(period)
    if allowed is None:
        return None
    return ["tar", "-czf", ARCHIVE_PATH, "--", allowed]


@app.get("/statements")
def list_statements():
    account_id = request.args.get("account_id", "")
    rows = fetch_statements(conn, account_id)
    return jsonify([{"id": r[0], "period": r[1]} for r in rows])


@app.get("/statements/download")
def download():
    name = request.args.get("name", "")
    path = resolve_statement_path(name)
    if path is None:
        abort(400)
    return send_file(path)


@app.get("/statements/archive")
def archive():
    period = request.args.get("period", "")
    command = build_archive_command(period)
    if command is None:
        abort(400)
    out = subprocess.run(command, shell=False, capture_output=True)
    return jsonify({"code": out.returncode})
