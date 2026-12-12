def test_application_starts_and_displays_empty_list(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"No students added yet." in response.data
    assert b"Total: 0" in response.data


def test_add_and_display_student(client):
    response = client.post(
        "/students",
        data={"name": "Ada Lovelace", "usn": "1AB23CS001", "course": "Computer Science"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Ada Lovelace" in response.data
    assert b"1AB23CS001" in response.data
    assert b"Computer Science" in response.data
    assert b"Total: 1" in response.data


def test_rejects_student_with_missing_fields(client):
    response = client.post(
        "/students",
        data={"name": "Ada Lovelace", "usn": "", "course": "Computer Science"},
    )

    assert response.status_code == 400
    assert b"Please fill in the name, USN, and course." in response.data


def test_delete_student(client):
    client.post(
        "/students",
        data={"name": "Ada Lovelace", "usn": "1AB23CS001", "course": "Computer Science"},
    )
    response = client.post("/students/1/delete", follow_redirects=True)

    assert response.status_code == 200
    assert b"Ada Lovelace" not in response.data
    assert b"Total: 0" in response.data


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}
