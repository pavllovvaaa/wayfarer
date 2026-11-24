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

def create_invitation(client, auth_headers, trip_id):
    return client.post(
        f"/trips/{trip_id}/invitations/",
        json={
            "invitee_email": "second@example.com"
        },
        headers=auth_headers
    )

def test_create_invitation(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    response = create_invitation(
        client,
        auth_headers,
        trip["id"]
    )

    assert response.status_code == 201

    data = response.json()

    assert data["trip_id"] == trip["id"]
    assert data["inviter_id"] == 1
    assert data["invitee_id"] == 2
    assert data["status"] == "pending"

def test_cannot_invite_nonexistent_user(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.post(
        f"/trips/{trip['id']}/invitations/",
        json={"invitee_email": "unknown@example.com"},
        headers=auth_headers
    )

    assert response.status_code == 404

def test_cannot_invite_yourself(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.post(
        f"/trips/{trip['id']}/invitations/",
        json={"invitee_email": "test@example.com"},
        headers=auth_headers
    )

    assert response.status_code == 400

def test_cannot_invite_existing_member(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = create_invitation(
        client,
        auth_headers,
        trip["id"]
    )

    assert response.status_code == 400

def test_cannot_create_duplicate_pending_invitation(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_second_user(client)

    first_response = create_invitation(
        client,
        auth_headers,
        trip["id"]
    )

    assert first_response.status_code == 201

    second_response = create_invitation(
        client,
        auth_headers,
        trip["id"]
    )

    assert second_response.status_code == 400

def test_get_incoming_invitations(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    create_invitation(
        client,
        auth_headers,
        trip["id"]
    )

    response = client.get(
        "/invitations/",
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "pending"

def test_accept_invitation(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    invitation = create_invitation(
        client,
        auth_headers,
        trip["id"]
    ).json()

    response = client.post(
        f"/invitations/{invitation['id']}/accept",
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "accepted"

    members_response = client.get(
        f"/trips/{trip['id']}/members/",
        headers=auth_headers
    )

    assert members_response.status_code == 200
    assert len(members_response.json()) == 1
    assert members_response.json()[0]["user_id"] == 2
    assert members_response.json()[0]["role"] == "viewer"

def test_decline_invitation(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    invitation = create_invitation(
        client,
        auth_headers,
        trip["id"]
    ).json()

    response = client.post(
        f"/invitations/{invitation['id']}/decline",
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "declined"

def test_cannot_accept_another_users_invitation(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    invitation = create_invitation(
        client,
        auth_headers,
        trip["id"]
    ).json()

    response = client.post(
        f"/invitations/{invitation['id']}/accept",
        headers=auth_headers
    )

    assert response.status_code == 404

def test_cannot_accept_invitation_twice(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    invitation = create_invitation(
        client,
        auth_headers,
        trip["id"]
    ).json()

    first_response = client.post(
        f"/invitations/{invitation['id']}/accept",
        headers=second_user_headers
    )

    assert first_response.status_code == 200

    second_response = client.post(
        f"/invitations/{invitation['id']}/accept",
        headers=second_user_headers
    )

    assert second_response.status_code == 400

def test_cannot_get_invitations_without_authentication(client):
    response = client.get("/invitations/")

    assert response.status_code == 401

def test_cannot_create_invitation_without_authentication(client):
    response = client.post(
        "/trips/1/invitations/",
        json={"invitee_email": "second@example.com"}
    )

    assert response.status_code == 401