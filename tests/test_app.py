from fastapi.testclient import TestClient
from src.app import app, activities

client = TestClient(app)


def test_get_activities():
    resp = client.get("/activities")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    # must contain at least one known activity
    assert "Basketball" in data


def test_signup_and_unregister_flow():
    activity = "Chess Club"
    email = "test_student@mergington.edu"

    # Ensure not already signed up
    if email in activities[activity]["participants"]:
        activities[activity]["participants"].remove(email)

    # Sign up
    resp = client.post(f"/activities/{activity}/signup?email={email}")
    assert resp.status_code == 200
    payload = resp.json()
    assert "Signed up" in payload["message"]
    assert email in activities[activity]["participants"]

    # Signing up again should fail
    resp2 = client.post(f"/activities/{activity}/signup?email={email}")
    assert resp2.status_code == 400

    # Unregister
    resp3 = client.delete(f"/activities/{activity}/unregister?email={email}")
    assert resp3.status_code == 200
    payload3 = resp3.json()
    assert "Unregistered" in payload3["message"]
    assert email not in activities[activity]["participants"]

    # Unregistering again should fail
    resp4 = client.delete(f"/activities/{activity}/unregister?email={email}")
    assert resp4.status_code == 400


def test_signup_nonexistent_activity():
    resp = client.post("/activities/NoActivityHere/signup?email=foo@bar.com")
    assert resp.status_code == 404


def test_unregister_nonexistent_activity():
    resp = client.delete("/activities/NoActivityHere/unregister?email=foo@bar.com")
    assert resp.status_code == 404
