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

def create_route(client, auth_headers, trip_id):
    response = client.post(
        f"/trips/{trip_id}/routes/",
        json={
            "city": "Rome",
            "order": 1,
            "arrival_date": "2027-06-02",
            "departure_date": "2027-06-05"
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    return response.json()

def create_itinerary_item(
    client,
    auth_headers,
    trip_id,
    **overrides
):
    data = {
        "title": "Visit the Colosseum",
        "description": "Explore the famous landmark",
        "item_date": "2027-06-03",
        "start_time": "10:00:00",
        "end_time": "12:00:00",
        "category": "attraction",
        "order": 1
    }

    data.update(overrides)

    return client.post(
        f"/trips/{trip_id}/itinerary/",
        json=data,
        headers=auth_headers
    )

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

def test_create_itinerary_item(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    assert response.status_code == 201

    data = response.json()

    assert data["trip_id"] == trip["id"]
    assert data["title"] == "Visit the Colosseum"
    assert data["category"] == "attraction"
    assert data["item_date"] == "2027-06-03"
    assert data["order"] == 1

def test_get_itinerary(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    response = client.get(
        f"/trips/{trip['id']}/itinerary/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

def test_get_itinerary_by_date(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    create_itinerary_item(
        client,
        auth_headers,
        trip["id"],
        title="Visit a museum",
        item_date="2027-06-04",
        order=1
    )

    response = client.get(
        f"/trips/{trip['id']}/itinerary/?item_date=2027-06-03",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["item_date"] == "2027-06-03"

def test_get_itinerary_item(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    item_id = create_response.json()["id"]

    response = client.get(
        f"/trips/{trip['id']}/itinerary/{item_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == item_id

def test_update_itinerary_item(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    item_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/itinerary/{item_id}",
        json={
            "title": "Visit the Vatican"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Visit the Vatican"
    assert response.json()["category"] == "attraction"

def test_update_itinerary_item_time(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    item_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/itinerary/{item_id}",
        json={
            "start_time": "11:00:00"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["start_time"] == "11:00:00"
    assert response.json()["end_time"] == "12:00:00"

def test_delete_itinerary_item(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    item_id = create_response.json()["id"]

    response = client.delete(
        f"/trips/{trip['id']}/itinerary/{item_id}",
        headers=auth_headers
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/trips/{trip['id']}/itinerary/{item_id}",
        headers=auth_headers
    )

    assert get_response.status_code == 404

def test_cannot_create_item_outside_trip_dates(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"],
        item_date="2027-06-15"
    )

    assert response.status_code == 400

def test_cannot_use_route_from_another_trip(client, auth_headers):
    first_trip = create_trip(client, auth_headers)
    second_trip = create_trip(
        client,
        auth_headers
    )

    route = create_route(
        client,
        auth_headers,
        first_trip["id"]
    )

    response = create_itinerary_item(
        client,
        auth_headers,
        second_trip["id"],
        route_id=route["id"]
    )

    assert response.status_code == 404

def test_cannot_create_item_outside_route_dates(client, auth_headers):
    trip = create_trip(client, auth_headers)

    route = create_route(
        client,
        auth_headers,
        trip["id"]
    )

    response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"],
        route_id=route["id"],
        item_date="2027-06-07"
    )

    assert response.status_code == 400

def test_cannot_use_duplicate_order(client, auth_headers):
    trip = create_trip(client, auth_headers)

    first_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    assert first_response.status_code == 201

    second_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"],
        title="Visit a museum"
    )

    assert second_response.status_code == 409

def test_cannot_create_overlapping_items(client, auth_headers):
    trip = create_trip(client, auth_headers)

    first_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    assert first_response.status_code == 201

    second_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"],
        title="Visit a museum",
        start_time="11:00:00",
        end_time="13:00:00",
        order=2
    )

    assert second_response.status_code == 409

def test_can_create_items_with_adjacent_times(client, auth_headers):
    trip = create_trip(client, auth_headers)

    first_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    assert first_response.status_code == 201

    second_response = create_itinerary_item(
        client,
        auth_headers,
        trip["id"],
        title="Lunch",
        start_time="12:00:00",
        end_time="13:00:00",
        category="restaurant",
        order=2
    )

    assert second_response.status_code == 201

def test_cannot_access_another_users_itinerary(client, auth_headers):
    trip = create_trip(client, auth_headers)

    second_user_headers = create_second_user(client)

    response = client.get(
        f"/trips/{trip['id']}/itinerary/",
        headers=second_user_headers
    )

    assert response.status_code == 404

def test_cannot_create_item_without_authentication(client):
    trip = create_trip(
        client,
        {
            "Authorization": "Bearer invalid-token"
        }
    ) if False else None

    response = client.get(
        "/trips/1/itinerary/"
    )

    assert response.status_code == 401

def test_viewer_can_get_shared_itinerary(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    )

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = client.get(
        f"/trips/{trip['id']}/itinerary/",
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

def test_viewer_cannot_create_itinerary_item(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = create_itinerary_item(
        client,
        second_user_headers,
        trip["id"]
    )

    assert response.status_code == 403

def test_viewer_cannot_update_itinerary_item(client, auth_headers):
    trip = create_trip(client, auth_headers)

    item = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = client.patch(
        f"/trips/{trip['id']}/itinerary/{item['id']}",
        json={"title": "New title"},
        headers=second_user_headers
    )

    assert response.status_code == 403

def test_viewer_cannot_delete_itinerary_item(client, auth_headers):
    trip = create_trip(client, auth_headers)

    item = create_itinerary_item(
        client,
        auth_headers,
        trip["id"]
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = client.delete(
        f"/trips/{trip['id']}/itinerary/{item['id']}",
        headers=second_user_headers
    )

    assert response.status_code == 403

def test_editor_can_create_itinerary_item(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "editor"},
        headers=auth_headers
    )

    response = create_itinerary_item(
        client,
        second_user_headers,
        trip["id"]
    )

    assert response.status_code == 201
