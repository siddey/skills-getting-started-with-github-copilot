from src.app import activities


EMAIL = "newstudent@mergington.edu"
ACTIVITY = "Chess Club"


def test_get_activities_returns_all_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert set(response.json()) == set(activities)


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code in (307, 308)
    assert response.headers["location"] == "/static/index.html"


def test_signup_adds_participant(client):
    response = client.post(f"/activities/{ACTIVITY}/signup", params={"email": EMAIL})

    assert response.status_code == 200
    assert EMAIL in client.get("/activities").json()[ACTIVITY]["participants"]


def test_signup_unknown_activity_returns_404(client):
    response = client.post("/activities/Unknown/signup", params={"email": EMAIL})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_duplicate_returns_400(client):
    existing = activities[ACTIVITY]["participants"][0]

    response = client.post(f"/activities/{ACTIVITY}/signup", params={"email": existing})

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up"


def test_unregister_removes_participant(client):
    existing = activities[ACTIVITY]["participants"][0]

    response = client.delete(f"/activities/{ACTIVITY}/signup", params={"email": existing})

    assert response.status_code == 200
    assert existing not in client.get("/activities").json()[ACTIVITY]["participants"]


def test_unregister_unknown_participant_returns_404(client):
    response = client.delete(f"/activities/{ACTIVITY}/signup", params={"email": EMAIL})

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"


def test_unregister_unknown_activity_returns_404(client):
    response = client.delete("/activities/Unknown/signup", params={"email": EMAIL})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_then_unregister_round_trip(client):
    client.post(f"/activities/{ACTIVITY}/signup", params={"email": EMAIL})

    response = client.delete(f"/activities/{ACTIVITY}/signup", params={"email": EMAIL})

    assert response.status_code == 200
    assert EMAIL not in client.get("/activities").json()[ACTIVITY]["participants"]
