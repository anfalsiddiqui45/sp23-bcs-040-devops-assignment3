import json

import app as portal


def test_valid_submission_is_saved_and_displayed(tmp_path, monkeypatch):
    monkeypatch.setattr(portal, "SUBMISSIONS_FILE", tmp_path / "submissions.json")
    response = portal.app.test_client().post("/", data={
        "student_name": "Ayesha Khan",
        "registration_number": "SP00-BCS-000",
        "assignment_title": "DevOps",
        "submission_url": "https://example.com/submission",
    })
    assert response.status_code == 201
    assert "Ayesha Khan" in response.get_data(as_text=True)
    assert len(json.loads((tmp_path / "submissions.json").read_text())) == 1


def test_missing_registration_number_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(portal, "SUBMISSIONS_FILE", tmp_path / "submissions.json")
    response = portal.app.test_client().post("/", data={
        "student_name": "Ayesha Khan", "registration_number": "",
        "assignment_title": "DevOps", "submission_url": "https://example.com/submission",
    })
    assert response.status_code == 400
    assert not (tmp_path / "submissions.json").exists()


def test_invalid_submission_url_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(portal, "SUBMISSIONS_FILE", tmp_path / "submissions.json")
    response = portal.app.test_client().post("/", data={
        "student_name": "Ayesha Khan", "registration_number": "SP00-BCS-000",
        "assignment_title": "DevOps", "submission_url": "not-a-url",
    })
    assert response.status_code == 400
    assert not (tmp_path / "submissions.json").exists()
