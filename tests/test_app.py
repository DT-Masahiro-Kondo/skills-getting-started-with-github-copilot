import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def client(monkeypatch):
    test_activities = {
        "Test Activity": {
            "description": "A test activity",
            "schedule": "Fridays",
            "max_participants": 4,
            "participants": [
                "remove@mergington.edu",
                "keep@mergington.edu",
                "remove@mergington.edu",
            ],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)
    return TestClient(app_module.app)


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_static_index_is_served(client):
    response = client.get("/static/index.html")

    assert response.status_code == 200
    assert "<title>Mergington High School Activities</title>" in response.text


def test_get_activities_returns_activity_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {
        "Test Activity": {
            "description": "A test activity",
            "schedule": "Fridays",
            "max_participants": 4,
            "participants": [
                "remove@mergington.edu",
                "keep@mergington.edu",
                "remove@mergington.edu",
            ],
        }
    }


def test_signup_adds_participant(client):
    response = client.post(
        "/activities/Test Activity/signup",
        params={"email": "new@mergington.edu"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up new@mergington.edu for Test Activity"
    }
    assert "new@mergington.edu" in client.get("/activities").json()[
        "Test Activity"
    ]["participants"]


def test_signup_rejects_duplicate_participant(client):
    response = client.post(
        "/activities/Test Activity/signup",
        params={"email": "keep@mergington.edu"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Student already signed up for this activity"
    )


def test_signup_rejects_unknown_activity(client):
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": "new@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client):
    response = client.delete(
        "/activities/Test Activity/signup",
        params={"email": "remove@mergington.edu"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered remove@mergington.edu from Test Activity"
    }
    assert client.get("/activities").json()["Test Activity"]["participants"] == [
        "keep@mergington.edu"
    ]


def test_unregister_rejects_unregistered_participant(client):
    response = client.delete(
        "/activities/Test Activity/signup",
        params={"email": "not-signed-up@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Student is not signed up for this activity"
    )


def test_unregister_rejects_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown/signup",
        params={"email": "remove@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
