import json
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
REPORTS_DIR = Path("received-reports")


@app.post("/report")
def receive_report():
    report = request.get_json(silent=True)
    if not isinstance(report, dict) or "summary" not in report:
        return jsonify(error="Expected a test report JSON object."), 400
    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "latest-report.json").write_text(json.dumps(report, indent=2))
    return jsonify(status="received")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
