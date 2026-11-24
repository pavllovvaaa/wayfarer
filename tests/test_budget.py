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

def create_expense(
    client,
    auth_headers,
    trip_id,
    **overrides
):
    data = {
        "title": "Hotel booking",
        "description": "Three nights in Rome",
        "amount": 250.50,
        "currency": "EUR",
        "category": "accommodation",
        "expense_date": "2027-06-03"
    }

    data.update(overrides)

    return client.post(
        f"/trips/{trip_id}/expenses/",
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

def test_create_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    assert response.status_code == 201

    data = response.json()

    assert data["trip_id"] == trip["id"]
    assert data["title"] == "Hotel booking"
    assert data["description"] == "Three nights in Rome"
    assert float(data["amount"]) == 250.50
    assert data["currency"] == "EUR"
    assert data["category"] == "accommodation"
    assert data["expense_date"] == "2027-06-03"

def test_create_expense_without_description(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        description=None
    )

    assert response.status_code == 201
    assert response.json()["description"] is None

def test_create_expense_with_different_category(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        title="Restaurant",
        category="food"
    )

    assert response.status_code == 201
    assert response.json()["category"] == "food"

def test_cannot_create_expense_for_nonexistent_trip(client, auth_headers):
    response = create_expense(
        client,
        auth_headers,
        999
    )

    assert response.status_code == 404

def test_cannot_create_expense_outside_trip_dates(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        expense_date="2027-06-15"
    )

    assert response.status_code == 400

def test_cannot_create_expense_before_trip_dates(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        expense_date="2027-05-20"
    )

    assert response.status_code == 400

def test_get_expenses(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    create_expense(
        client,
        auth_headers,
        trip["id"],
        title="Lunch",
        amount=35,
        category="food",
        expense_date="2027-06-04"
    )

    response = client.get(
        f"/trips/{trip['id']}/expenses/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 2

def test_get_empty_expenses_list(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.get(
        f"/trips/{trip['id']}/expenses/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json() == []

def test_get_expenses_by_date(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    create_expense(
        client,
        auth_headers,
        trip["id"],
        title="Lunch",
        category="food",
        expense_date="2027-06-04"
    )

    response = client.get(
        f"/trips/{trip['id']}/expenses/?expense_date=2027-06-03",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["expense_date"] == "2027-06-03"

def test_get_expenses_by_category(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    create_expense(
        client,
        auth_headers,
        trip["id"],
        title="Lunch",
        category="food"
    )

    response = client.get(
        f"/trips/{trip['id']}/expenses/?category=food",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "food"

def test_get_expenses_by_date_and_category(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_expense(
        client,
        auth_headers,
        trip["id"],
        category="food"
    )

    create_expense(
        client,
        auth_headers,
        trip["id"],
        title="Transport",
        category="transport"
    )

    create_expense(
        client,
        auth_headers,
        trip["id"],
        title="Lunch",
        category="food",
        expense_date="2027-06-04"
    )

    response = client.get(
        f"/trips/{trip['id']}/expenses/?expense_date=2027-06-03&category=food",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "food"
    assert response.json()[0]["expense_date"] == "2027-06-03"

def test_cannot_get_expenses_for_another_users_trip(client, auth_headers):
    trip = create_trip(client, auth_headers)

    second_user_headers = create_second_user(client)

    response = client.get(
        f"/trips/{trip['id']}/expenses/",
        headers=second_user_headers
    )

    assert response.status_code == 404

def test_cannot_get_expenses_for_nonexistent_trip(client, auth_headers):
    response = client.get(
        "/trips/999/expenses/",
        headers=auth_headers
    )

    assert response.status_code == 404

def test_get_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.get(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == expense_id

def test_cannot_get_nonexistent_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.get(
        f"/trips/{trip['id']}/expenses/999",
        headers=auth_headers
    )

    assert response.status_code == 404

def test_cannot_get_expense_from_another_trip(client, auth_headers):
    first_trip = create_trip(client, auth_headers)
    second_trip = create_trip(client, auth_headers)

    expense = create_expense(
        client,
        auth_headers,
        first_trip["id"]
    ).json()

    response = client.get(
        f"/trips/{second_trip['id']}/expenses/{expense['id']}",
        headers=auth_headers
    )

    assert response.status_code == 404

def test_update_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={
            "title": "New hotel"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New hotel"
    assert response.json()["category"] == "accommodation"

def test_update_expense_amount(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={
            "amount": 300
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert float(response.json()["amount"]) == 300

def test_update_expense_category(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={
            "category": "food"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["category"] == "food"

def test_update_expense_description_to_null(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={
            "description": None
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["description"] is None

def test_cannot_update_expense_with_empty_data(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={},
        headers=auth_headers
    )

    assert response.status_code == 400

def test_cannot_set_required_expense_field_to_null(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={
            "title": None
        },
        headers=auth_headers
    )

    assert response.status_code == 400

def test_cannot_update_expense_date_outside_trip(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={
            "expense_date": "2027-06-15"
        },
        headers=auth_headers
    )

    assert response.status_code == 400

def test_cannot_update_nonexistent_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.patch(
        f"/trips/{trip['id']}/expenses/999",
        json={
            "title": "New title"
        },
        headers=auth_headers
    )

    assert response.status_code == 404

def test_cannot_update_another_users_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    second_user_headers = create_second_user(client)

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={
            "title": "Changed by another user"
        },
        headers=second_user_headers
    )

    assert response.status_code == 404

def test_delete_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.delete(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        headers=auth_headers
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        headers=auth_headers
    )

    assert get_response.status_code == 404

def test_cannot_delete_nonexistent_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.delete(
        f"/trips/{trip['id']}/expenses/999",
        headers=auth_headers
    )

    assert response.status_code == 404

def test_cannot_delete_another_users_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    second_user_headers = create_second_user(client)

    response = client.delete(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        headers=second_user_headers
    )

    assert response.status_code == 404

def test_cannot_create_expense_with_zero_amount(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        amount=0
    )

    assert response.status_code == 422

def test_cannot_create_expense_with_negative_amount(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        amount=-100
    )

    assert response.status_code == 422

def test_cannot_create_expense_with_invalid_currency(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        currency="GBP"
    )

    assert response.status_code == 422

def test_cannot_create_expense_with_invalid_category(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        category="invalid"
    )

    assert response.status_code == 422

def test_cannot_create_expense_with_short_title(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        title="A"
    )

    assert response.status_code == 422

def test_cannot_create_expense_with_too_many_decimal_places(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = create_expense(
        client,
        auth_headers,
        trip["id"],
        amount=10.123
    )

    assert response.status_code == 422

def test_cannot_update_expense_with_negative_amount(client, auth_headers):
    trip = create_trip(client, auth_headers)

    create_response = create_expense(
        client,
        auth_headers,
        trip["id"]
    )

    expense_id = create_response.json()["id"]

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense_id}",
        json={
            "amount": -50
        },
        headers=auth_headers
    )

    assert response.status_code == 422

def test_cannot_get_expenses_without_authentication(client):
    response = client.get(
        "/trips/1/expenses/"
    )

    assert response.status_code == 401

def test_cannot_create_expense_without_authentication(client):
    response = client.post(
        "/trips/1/expenses/",
        json={
            "title": "Hotel",
            "amount": 100,
            "currency": "EUR",
            "category": "accommodation",
            "expense_date": "2027-06-03"
        }
    )

    assert response.status_code == 401

def test_cannot_update_expense_without_authentication(client):
    response = client.patch(
        "/trips/1/expenses/1",
        json={
            "title": "New title"
        }
    )

    assert response.status_code == 401

def test_cannot_delete_expense_without_authentication(client):
    response = client.delete(
        "/trips/1/expenses/1"
    )

    assert response.status_code == 401

def test_viewer_can_get_shared_expenses(client, auth_headers):
    trip = create_trip(client, auth_headers)
    create_expense(client, auth_headers, trip["id"])

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = client.get(
        f"/trips/{trip['id']}/expenses/",
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

def test_viewer_cannot_create_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "viewer"},
        headers=auth_headers
    )

    response = create_expense(
        client,
        second_user_headers,
        trip["id"]
    )

    assert response.status_code == 403

def test_viewer_cannot_update_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    expense = create_expense(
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
        f"/trips/{trip['id']}/expenses/{expense['id']}",
        json={"title": "Changed title"},
        headers=second_user_headers
    )

    assert response.status_code == 403

def test_viewer_cannot_delete_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    expense = create_expense(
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
        f"/trips/{trip['id']}/expenses/{expense['id']}",
        headers=second_user_headers
    )

    assert response.status_code == 403

def test_editor_can_create_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "editor"},
        headers=auth_headers
    )

    response = create_expense(
        client,
        second_user_headers,
        trip["id"]
    )

    assert response.status_code == 201

def test_editor_can_update_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    expense = create_expense(
        client,
        auth_headers,
        trip["id"]
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "editor"},
        headers=auth_headers
    )

    response = client.patch(
        f"/trips/{trip['id']}/expenses/{expense['id']}",
        json={"title": "Updated by editor"},
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated by editor"

def test_editor_can_delete_expense(client, auth_headers):
    trip = create_trip(client, auth_headers)

    expense = create_expense(
        client,
        auth_headers,
        trip["id"]
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f"/trips/{trip['id']}/members/",
        json={"user_id": 2, "role": "editor"},
        headers=auth_headers
    )

    response = client.delete(
        f"/trips/{trip['id']}/expenses/{expense['id']}",
        headers=second_user_headers
    )

    assert response.status_code == 204