
import uuid


def create_authenticated_user(client):
    """Register a unique user and return their JWT headers."""

    unique_id = uuid.uuid4().hex[:10]

    response = client.post(
        "/register",
        json={
            "username": f"calcuser_{unique_id}",
            "email": f"calcuser_{unique_id}@example.com",
            "password": "SecurePass123!"
        }
    )

    assert response.status_code == 201

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def test_browse_calculations(client):
    """Verify that an authenticated user can browse calculations."""

    headers = create_authenticated_user(client)

    response = client.get("/calculations/", headers=headers)

    assert response.status_code == 200
    assert response.json() == []


def test_browse_calculations_with_records(client):
    """Verify that a user can browse their own calculations."""

    headers = create_authenticated_user(client)

    client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=headers
    )

    response = client.get("/calculations/", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["result"] == 15


def test_create_calculation(client):
    """Verify that an authenticated user can create a calculation."""

    headers = create_authenticated_user(client)

    response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=headers
    )

    assert response.status_code == 201

    data = response.json()

    assert data["a"] == 10
    assert data["b"] == 5
    assert data["type"] == "Add"
    assert data["result"] == 15


def test_read_calculation(client):
    """Verify that a user can retrieve their own calculation."""

    headers = create_authenticated_user(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=headers
    )

    calculation_id = create_response.json()["id"]

    response = client.get(
        f"/calculations/{calculation_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == calculation_id
    assert response.json()["result"] == 15


def test_update_calculation(client):
    """Verify that a user can update their own calculation."""

    headers = create_authenticated_user(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=headers
    )

    calculation_id = create_response.json()["id"]

    response = client.put(
        f"/calculations/{calculation_id}",
        json={"a": 20, "b": 4, "type": "Multiply"},
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == calculation_id
    assert data["a"] == 20
    assert data["b"] == 4
    assert data["type"] == "Multiply"
    assert data["result"] == 80


def test_delete_calculation(client):
    """Verify that a user can delete their own calculation."""

    headers = create_authenticated_user(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=headers
    )

    calculation_id = create_response.json()["id"]

    response = client.delete(
        f"/calculations/{calculation_id}",
        headers=headers
    )

    assert response.status_code == 200

    read_response = client.get(
        f"/calculations/{calculation_id}",
        headers=headers
    )

    assert read_response.status_code == 404


def test_read_calculation_not_found(client):
    """Verify that a nonexistent calculation returns 404."""

    headers = create_authenticated_user(client)

    response = client.get(
        "/calculations/999999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["error"] == "Calculation not found."


def test_update_calculation_not_found(client):
    """Verify that updating a nonexistent calculation returns 404."""

    headers = create_authenticated_user(client)

    response = client.put(
        "/calculations/999999",
        json={"a": 20, "b": 4, "type": "Multiply"},
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["error"] == "Calculation not found."


def test_delete_calculation_not_found(client):
    """Verify that deleting a nonexistent calculation returns 404."""

    headers = create_authenticated_user(client)

    response = client.delete(
        "/calculations/999999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["error"] == "Calculation not found."


def test_divide_by_zero(client):
    """Verify that division by zero is rejected."""

    headers = create_authenticated_user(client)

    response = client.post(
        "/calculations/",
        json={"a": 10, "b": 0, "type": "Divide"},
        headers=headers
    )

    assert response.status_code == 400


def test_invalid_calculation_type(client):
    """Verify that unsupported calculation types are rejected."""

    headers = create_authenticated_user(client)

    response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Power"},
        headers=headers
    )

    assert response.status_code == 400


def test_non_finite_calculation_value(client):
    """Verify that non-finite numbers are rejected."""

    headers = create_authenticated_user(client)

    response = client.post(
        "/calculations/",
        content='{"a": NaN, "b": 5, "type": "Add"}',
        headers={
            **headers,
            "Content-Type": "application/json"
        }
    )

    assert response.status_code == 400


def test_calculations_require_authentication(client):
    """Verify that unauthenticated requests are rejected."""

    response = client.get("/calculations/")

    assert response.status_code == 401


def test_user_cannot_access_another_users_calculation(client):
    """Verify that users cannot access another user's calculation."""

    owner_headers = create_authenticated_user(client)
    other_headers = create_authenticated_user(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=owner_headers
    )

    calculation_id = create_response.json()["id"]

    response = client.get(
        f"/calculations/{calculation_id}",
        headers=other_headers
    )

    assert response.status_code == 404


def test_user_cannot_update_another_users_calculation(client):
    """Verify that users cannot update another user's calculation."""

    owner_headers = create_authenticated_user(client)
    other_headers = create_authenticated_user(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=owner_headers
    )

    calculation_id = create_response.json()["id"]

    response = client.put(
        f"/calculations/{calculation_id}",
        json={"a": 20, "b": 4, "type": "Multiply"},
        headers=other_headers
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_calculation(client):
    """Verify that users cannot delete another user's calculation."""

    owner_headers = create_authenticated_user(client)
    other_headers = create_authenticated_user(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=owner_headers
    )

    calculation_id = create_response.json()["id"]

    response = client.delete(
        f"/calculations/{calculation_id}",
        headers=other_headers
    )

    assert response.status_code == 404
