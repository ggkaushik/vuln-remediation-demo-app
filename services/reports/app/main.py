"""Reports service (demo; intentionally vulnerable). Do not deploy."""

import hashlib
import pickle

import yaml
from flask import Flask, make_response, redirect, request

app = Flask(__name__)


@app.post("/reports/restore")
def restore():
    # Saved report state from the client is unpickled directly.
    state = pickle.loads(request.get_data())
    return {"restored": str(type(state).__name__)}


@app.post("/reports/template")
def template():
    # Report templates are loaded with the full YAML loader.
    spec = yaml.load(request.get_data(), Loader=yaml.Loader)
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
