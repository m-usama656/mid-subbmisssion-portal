"""Assignment Submission Portal (Flask)."""
import json
import os
from urllib.parse import urlparse

from flask import Flask, jsonify, redirect, render_template, request, url_for


def is_valid_url(url):
    """A valid submission link is an http(s) URL with a host and no spaces."""
    if not isinstance(url, str) or not url:
        return False
    parts = urlparse(url)
    return parts.scheme in ("http", "https") and bool(parts.netloc) and " " not in url


def validate(form):
    """Return a dict of field -> error message (empty dict means valid)."""
    errors = {}
    if not form.get("name"):
        errors["name"] = "Name is required."
    if not form.get("reg_no"):
        errors["reg_no"] = "Registration number is required."
    if not form.get("title"):
        errors["title"] = "Assignment title is required."
    if not form.get("url"):
        errors["url"] = "Submission URL is required."
    elif not is_valid_url(form["url"]):
        errors["url"] = "Enter a valid URL starting with http:// or https://"
    return errors


def load_submissions(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_submissions(path, items):
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def create_app(data_file=None):
    app = Flask(__name__)
    app.config["DATA_FILE"] = data_file or os.path.join(
        os.environ.get("DATA_DIR", "data"), "submissions.json")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.get("/")
    def index():
        subs = load_submissions(app.config["DATA_FILE"])
        return render_template("index.html", errors={}, form={}, submissions=subs)

    @app.post("/submit")
    def submit():
        form = {k: request.form.get(k, "").strip() for k in ("name", "reg_no", "title", "url")}
        errors = validate(form)
        path = app.config["DATA_FILE"]
        if errors:
            subs = load_submissions(path)
            return render_template("index.html", errors=errors, form=form, submissions=subs), 400
        items = load_submissions(path)
        items.append(form)
        save_submissions(path, items)
        return redirect(url_for("index"), code=303)

    return app


app = create_app()

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0").lower() in ("1", "true", "yes")
    app.run(host=host, port=port, debug=debug)