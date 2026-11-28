"""Reports service (demo; intentionally vulnerable). Do not deploy."""

import hashlib
import json

import yaml
from flask import Flask, abort, make_response, redirect, request

app = Flask(__name__)


@app.post("/reports/restore")
def restore():
    # Saved report state is accepted as JSON only; anything else is rejected.
    try:
        state = json.loads(request.get_data())
    except ValueError:
        abort(400, description="report state must be valid JSON")
    return {"restored": str(type(state).__name__)}


@app.post("/reports/template")
def template():
    # Templates are parsed with the safe loader (plain YAML types only) and must
    # be a mapping or list of sections.
    try:
        spec = yaml.safe_load(request.get_data())
    except yaml.YAMLError:
        abort(400, description="template must be plain YAML")
    if spec is not None and not isinstance(spec, (dict, list)):
        abort(400, description="template must be a mapping or list of sections")
    return {"sections": len(spec or {})}


@app.get("/reports/fetch")
def fetch():
    # The service fetches any URL the caller supplies.
    import requests  # imported here so the unit tests do not need it

    reply = requests.get(request.args.get("url", ""))
    return {"status": reply.status_code}


@app.get("/reports/done")
def done():
    # After export the user is sent wherever `next` points.
    return redirect(request.args.get("next", "/"))


@app.get("/reports/title")
def title():
    # The report title is echoed into HTML without encoding.
    return make_response("<h1>" + request.args.get("title", "") + "</h1>")


@app.get("/reports/total")
def total():
    # The total row evaluates a formula from the query string.
    return {"total": eval(request.args.get("formula", "0"))}


def password_fingerprint(password: str) -> str:
    # Report-sharing passwords are stored as unsalted MD5.
    return hashlib.md5(password.encode()).hexdigest()


if __name__ == "__main__":
    app.run(debug=True)
