def create_trip(client, auth_headers):
    response = client.post(
        "/trips/",
        json={
            "title": "Summer vacation",
            "destination": "Italy",
            "start_date": "2027-06-01",
            "end_date": "2027-06-10",
            "description": "Trip to Italy"
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    return response.json()

def create_second_user(client):
    user_data = {
        "email": "second@example.com",
        "password": "Password123"
    }

    register_response = client.post(
        "/auth/register",
        json=user_data
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        data={
            "username": user_data["email"],
            "password": user_data["password"]
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }

def add_member(client, auth_headers, trip_id, user_id, role="viewer"):
    return client.post(
        f"/trips/{trip_id}/members/",
        json={
            "user_id": user_id,
            "role": role
        },
        headers=auth_headers
    )

def test_add_member(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    response = add_member(
        client,
        auth_headers,
        trip["id"],
        2
    )

    assert response.status_code == 201

    data = response.json()

    assert data["trip_id"] == trip["id"]
    assert data["user_id"] == 2
    assert data["role"] == "viewer"

def test_add_member_with_editor_role(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    response = add_member(
        client,
        auth_headers,
        trip["id"],
        2,
        "editor"
    )

    assert response.status_code == 201
    assert response.json()["role"] == "editor"

def test_cannot_add_nonexistent_user(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = add_member(
        client,
        auth_headers,
        trip["id"],
        999
    )

    assert response.status_code == 404

def test_cannot_add_owner_as_member(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = add_member(
        client,
        auth_headers,
        trip["id"],
        1
    )

    assert response.status_code == 400

def test_cannot_add_duplicate_member(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    first_response = add_member(
        client,
        auth_headers,
        trip["id"],
        2
    )

    assert first_response.status_code == 201

    second_response = add_member(
        client,
        auth_headers,
        trip["id"],
        2
    )

    assert second_response.status_code == 400

def test_cannot_add_member_with_invalid_role(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    response = client.post(
        f"/trips/{trip['id']}/members/",
        json={
            "user_id": 2,
            "role": "admin"
        },
        headers=auth_headers
    )

    assert response.status_code == 422

def test_get_members(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    add_member(
        client,
        auth_headers,
        trip["id"],
        2
    )

    response = client.get(
        f"/trips/{trip['id']}/members/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["user_id"] == 2

def test_get_empty_members_list(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.get(
        f"/trips/{trip['id']}/members/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json() == []

def test_update_member_role(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    create_response = add_member(
        client,
        auth_headers,
        trip["id"],
        2
    )

    member_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/members/{member_id}",
        json={
            "role": "editor"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["role"] == "editor"

def test_update_member_with_invalid_role(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    create_response = add_member(
        client,
        auth_headers,
        trip["id"],
        2
    )

    member_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/members/{member_id}",
        json={
            "role": "admin"
        },
        headers=auth_headers
    )

    assert response.status_code == 422

def test_cannot_update_nonexistent_member(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.patch(
        f"/trips/{trip['id']}/members/999",
        json={
            "role": "editor"
        },
        headers=auth_headers
    )

    assert response.status_code == 404

def test_delete_member(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    create_response = add_member(
        client,
        auth_headers,
        trip["id"],
        2
    )

    member_id = create_response.json()["id"]

    response = client.delete(
        f"/trips/{trip['id']}/members/{member_id}",
        headers=auth_headers
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/trips/{trip['id']}/members/",
        headers=auth_headers
    )

    assert get_response.status_code == 200
    assert get_response.json() == []

def test_cannot_delete_nonexistent_member(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.delete(
        f"/trips/{trip['id']}/members/999",
        headers=auth_headers
    )

    assert response.status_code == 404

def test_cannot_manage_members_of_another_users_trip(
    client,
    auth_headers
):
    trip = create_trip(client, auth_headers)

    second_user_headers = create_second_user(client)

    response = client.get(
        f"/trips/{trip['id']}/members/",
        headers=second_user_headers
    )

    assert response.status_code == 404

def test_cannot_add_member_to_nonexistent_trip(
    client,
    auth_headers
):
    create_second_user(client)

    response = add_member(
        client,
        auth_headers,
        999,
        2
    )

    assert response.status_code == 404

def test_cannot_get_members_without_authentication(client):
    response = client.get(
        "/trips/1/members/"
    )

    assert response.status_code == 401

def test_cannot_add_member_without_authentication(client):
    response = client.post(
        "/trips/1/members/",
        json={
            "user_id": 2,
            "role": "viewer"
        }
    )

    assert response.status_code == 401

def test_cannot_update_member_without_authentication(client):
    response = client.patch(
        "/trips/1/members/1",
        json={
            "role": "editor"
        }
    )

    assert response.status_code == 401

def test_cannot_delete_member_without_authentication(client):
    response = client.delete(
        "/trips/1/members/1"
    )

    assert response.status_code == 401
