"""Backend tests for the Mergington activities app.

Tests follow the Arrange-Act-Assert (AAA) pattern.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_get_activities_returns_all_activities():
    # Arrange: the app is running with its seeded activities
    # Act: fetch the list of activities
    response = client.get("/activities")
    # Assert: all nine activities are returned
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 9
    assert "Chess Club" in data
    assert "Soccer Club" in data
    assert "Art Club" in data
    assert "Math Club" in data


def test_signup_success():
    # Arrange: a student who is not yet signed up for Art Club
    email = "newstudent@mergington.edu"
    # Act: sign the student up for Art Club
    response = client.post("/activities/Art%20Club/signup", json={"email": email})
    # Assert: the signup succeeds and the student is listed as a participant
    assert response.status_code == 200
    assert email in response.json()["message"]
    assert email in client.get("/activities").json()["Art Club"]["participants"]


def test_signup_duplicate_returns_400():
    # Arrange: a student already signed up for Chess Club
    email = "michael@mergington.edu"
    # Act: try to sign the same student up again
    response = client.post("/activities/Chess%20Club/signup", json={"email": email})
    # Assert: the duplicate signup is rejected
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_signup_unknown_activity_returns_404():
    # Arrange: an activity name that does not exist
    # Act: try to sign up for it
    response = client.post(
        "/activities/Unknown%20Club/signup", json={"email": "nobody@mergington.edu"}
    )
    # Assert: the activity is not found
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_success():
    # Arrange: sign a student up for Drama Club first
    email = "tempstudent@mergington.edu"
    signup = client.post("/activities/Drama%20Club/signup", json={"email": email})
    assert signup.status_code == 200
    # Act: unregister the student
    response = client.delete(f"/activities/Drama%20Club/unregister?email={email}")
    # Assert: the student is removed from the participants list
    assert response.status_code == 200
    assert email not in client.get("/activities").json()["Drama Club"]["participants"]


def test_unregister_not_signed_up_returns_404():
    # Arrange: a student who never signed up for Gym Class
    email = "ghost@mergington.edu"
    # Act: try to unregister them
    response = client.delete(f"/activities/Gym%20Class/unregister?email={email}")
    # Assert: the unregister is rejected
    assert response.status_code == 404
    assert response.json()["detail"] == "Student not signed up for this activity"
