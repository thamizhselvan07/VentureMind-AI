"""Serve the VentureMind dashboard and report API on Vercel."""

import os
from urllib.error import URLError

from flask import Flask, jsonify, request, send_from_directory
from werkzeug.exceptions import BadRequest, RequestEntityTooLarge

from pathlib import Path

from dashboard.reporting import dashboard_data, gradio_report, is_gradio_endpoint, parse_brief

STATIC = Path(__file__).parent / "static"
ASSETS = {"": "index.html", "dashboard.css": "dashboard.css", "dashboard.js": "dashboard.js"}
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024


def manual_evidence(text, selected_ids, _catalog):
    if selected_ids:
        raise ValueError("Paste supporting evidence into the report form.")
    return text


def endpoint():
    return os.environ.get("MODEL_ENDPOINT", "").strip()


def model_name():
    return os.environ.get("MODEL_NAME", "VentureMind")


@app.after_request
def protect_response(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/", defaults={"asset": ""})
@app.get("/<asset>")
def dashboard(asset):
    entry = ASSETS.get(asset)
    if entry is None:
        return jsonify(error="Page not found."), 404
    return send_from_directory(STATIC, entry)


@app.get("/api/dashboard")
def dashboard_api():
    return jsonify(dashboard_data(endpoint() if is_gradio_endpoint(endpoint()) else "", model_name(), []))


@app.post("/api/report")
def report_api():
    if request.mimetype != "application/json":
        return jsonify(error="Send an application/json request."), 415
    try:
        brief = parse_brief(request.get_json(), [], endpoint(), manual_evidence)
    except RequestEntityTooLarge:
        return jsonify(error="The request is too large."), 413
    except BadRequest:
        return jsonify(error="Invalid JSON request."), 400
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    if not is_gradio_endpoint(endpoint()):
        return jsonify(error="Configure a model endpoint to generate a report."), 503
    try:
        return jsonify(report=gradio_report(endpoint(), *brief))
    except TimeoutError:
        return jsonify(error="The model timed out. Try again shortly."), 504
    except (URLError, OSError, KeyError, IndexError, TypeError):
        return jsonify(error="The model endpoint could not return a usable report."), 502
    except ValueError as exc:
        return jsonify(error=str(exc)), 502
