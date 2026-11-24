def create_trip(client, auth_headers):
    response = client.post(
        "/trips/",
        json={
            "title": "Путешествие по Италии",
            "destination": "Италия",
            "start_date": "2026-11-20",
            "end_date": "2026-11-25",
            "description": "Тестовое путешествие"
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    return response.json()

def test_create_trip_route(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    assert response.json()["city"] == "Рим"
    assert response.json()["order"] == 1

def test_get_trip_routes(client, auth_headers):
    trip = create_trip(client, auth_headers)

    routes = [
        {
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        {
            "city": "Флоренция",
            "order": 2,
            "arrival_date": "2026-11-22",
            "departure_date": "2026-11-24"
        }
    ]

    for route in routes:
        client.post(
            f"/trips/{trip['id']}/routes/",
            json=route,
            headers=auth_headers
        )

    response = client.get(
        f"/trips/{trip['id']}/routes/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["city"] == "Рим"
    assert response.json()[1]["city"] == "Флоренция"

def test_update_trip_route(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    )

    route_id = create_response.json()["id"]

    response = client.put(
        f"/trips/{trip['id']}/routes/{route_id}",
        json={
            "city": "Милан",
            "order": 1,
            "arrival_date": "2026-11-21",
            "departure_date": "2026-11-24"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["city"] == "Милан"

def test_delete_trip_route(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    )

    route_id = create_response.json()["id"]

    response = client.delete(
        f"/trips/{trip['id']}/routes/{route_id}",
        headers=auth_headers
    )

    assert response.status_code == 204

def test_create_route_with_dates_outside_trip(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-19",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    )

    assert response.status_code == 422

def test_create_route_with_duplicate_order(client, auth_headers):
    trip = create_trip(client, auth_headers)

    route_data = {
        "city": "Рим",
        "order": 1,
        "arrival_date": "2026-11-20",
        "departure_date": "2026-11-22"
    }

    first_response = client.post(
        f"/trips/{trip['id']}/routes/",
        json=route_data,
        headers=auth_headers
    )

    assert first_response.status_code == 201

    second_response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            **route_data,
            "city": "Милан"
        },
        headers=auth_headers
    )

    assert second_response.status_code == 409

def test_create_route_without_authentication(client):
    trip_response = client.post(
        "/auth/register",
        json={
            "email": "route_test@example.com",
            "password": "Password123"
        }
    )

    assert trip_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        data={
            "username": "route_test@example.com",
            "password": "Password123"
        }
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    trip = create_trip(client, headers)

    response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        }
    )

    assert response.status_code == 401

def test_create_route_with_overlapping_dates(client, auth_headers):
    trip = create_trip(client, auth_headers)

    client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    )

    response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Флоренция",
            "order": 2,
            "arrival_date": "2026-11-21",
            "departure_date": "2026-11-23"
        },
        headers=auth_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Route dates overlap with another city"

def test_update_route_with_overlapping_dates(client, auth_headers):
    trip = create_trip(client, auth_headers)

    first_route = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    ).json()

    second_route = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Флоренция",
            "order": 2,
            "arrival_date": "2026-11-22",
            "departure_date": "2026-11-24"
        },
        headers=auth_headers
    ).json()

    response = client.put(
        f"/trips/{trip['id']}/routes/{second_route['id']}",
        json={
            "city": "Флоренция",
            "order": 2,
            "arrival_date": "2026-11-21",
            "departure_date": "2026-11-24"
        },
        headers=auth_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Route dates overlap with another city"

def create_second_user(client):
    client.post(
        "/auth/register",
        json={
            "email": "second@example.com",
            "password": "Password123"
        }
    )

    login_response = client.post(
        "/auth/login",
        data={
            "username": "second@example.com",
            "password": "Password123"
        }
    )

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}

def test_viewer_can_get_shared_trip_routes(client, auth_headers):
    trip = create_trip(client, auth_headers)

    client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    )

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = client.get(
        f"/trips/{trip['id']}/routes/",
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

def test_viewer_cannot_create_trip_route(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=second_user_headers
    )

    assert response.status_code == 403

def test_editor_can_create_trip_route(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "editor"},
        headers=auth_headers
    )

    response = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=second_user_headers
    )

    assert response.status_code == 201
    assert response.json()["city"] == "Рим"

def test_editor_can_update_trip_route(client, auth_headers):
    trip = create_trip(client, auth_headers)

    route = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "editor"},
        headers=auth_headers
    )

    response = client.put(
        f"/trips/{trip['id']}/routes/{route['id']}",
        json={
            "city": "Милан",
            "order": 1,
            "arrival_date": "2026-11-21",
            "departure_date": "2026-11-24"
        },
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert response.json()["city"] == "Милан"

def test_editor_can_delete_trip_route(client, auth_headers):
    trip = create_trip(client, auth_headers)

    route = client.post(
        f"/trips/{trip['id']}/routes/",
        json={
            "city": "Рим",
            "order": 1,
            "arrival_date": "2026-11-20",
            "departure_date": "2026-11-22"
        },
        headers=auth_headers
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "editor"},
        headers=auth_headers
    )

    response = client.delete(
        f"/trips/{trip['id']}/routes/{route['id']}",
        headers=second_user_headers
    )

    assert response.status_code == 204