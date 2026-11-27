"""Statements service (demo; intentionally vulnerable)."""

import os
import subprocess

from flask import Flask, jsonify, request, send_file

from app.db import connect

app = Flask(__name__)
conn = connect()
STATEMENTS_DIR = os.environ.get("STATEMENTS_DIR", "/srv/statements")


@app.get("/statements")
def list_statements():
    account_id = request.args.get("account_id", "")
    # Query text is built from request input.
    rows = conn.execute(
        "SELECT id, period FROM statements WHERE account_id = '" + account_id + "'"
    ).fetchall()
    return jsonify([{"id": r[0], "period": r[1]} for r in rows])


@app.get("/statements/download")
def download():
    name = request.args.get("name", "")
    # The requested name is joined to the base directory without a containment check.
    return send_file(os.path.join(STATEMENTS_DIR, name))


@app.get("/statements/archive")
def archive():
    period = request.args.get("period", "")
    # A shell command is built from request input.
    out = subprocess.run("tar -czf /tmp/archive.tgz " + period, shell=True, capture_output=True)
    return jsonify({"code": out.returncode})
