import json
import os
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, render_template, request

app = Flask(__name__)
SUBMISSIONS_FILE = Path(os.environ.get("SUBMISSIONS_FILE", "submissions.json"))


def read_submissions():
    if not SUBMISSIONS_FILE.exists():
        return []
    return json.loads(SUBMISSIONS_FILE.read_text())


def save_submission(data):
    submissions = read_submissions()
    submissions.append(data)
    SUBMISSIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SUBMISSIONS_FILE.write_text(json.dumps(submissions, indent=2))


def validate_submission(data):
    required = ("student_name", "registration_number", "assignment_title", "submission_url")
    if any(not str(data.get(field, "")).strip() for field in required):
        return "All fields are required."
    parsed = urlparse(data["submission_url"])
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return "Submission URL must be a valid HTTP or HTTPS URL."
    return None


@app.route("/", methods=["GET", "POST"])
def submissions():
    error = None
    if request.method == "POST":
        data = {key: request.form.get(key, "").strip() for key in
                ("student_name", "registration_number", "assignment_title", "submission_url")}
        error = validate_submission(data)
        if error:
            return render_template("index.html", error=error, submissions=read_submissions()), 400
        save_submission(data)
        return render_template("index.html", error=None, submissions=read_submissions()), 201
    return render_template("index.html", error=error, submissions=read_submissions())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
