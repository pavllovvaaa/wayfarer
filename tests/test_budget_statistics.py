from decimal import Decimal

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

def test_get_budget_statistics(client, auth_headers):
    trip = create_trip(client, auth_headers)
    trip_id = trip["id"]

    create_expense(
        client,
        auth_headers,
        trip_id,
        amount="100.00",
        category="food"
    )

    create_expense(
        client,
        auth_headers,
        trip_id,
        amount="200.00",
        category="food"
    )

    create_expense(
        client,
        auth_headers,
        trip_id,
        amount="300.00",
        category="transport"
    )

    response = client.get(
        f"/trips/{trip_id}/expenses/statistics",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_expenses_count"] == 3
    assert len(data["currencies"]) == 1

    eur = data["currencies"][0]

    assert eur["currency"] == "EUR"
    assert Decimal(eur["total_amount"]) == Decimal("600.00")
    assert eur["expense_count"] == 3

    categories = {
        item["category"]: item
        for item in eur["categories"]
    }

    assert Decimal(categories["food"]["amount"]) == Decimal("300.00")
    assert Decimal(categories["food"]["percentage"]) == Decimal("50.00")
    assert categories["food"]["expense_count"] == 2

    assert Decimal(categories["transport"]["amount"]) == Decimal("300.00")
    assert Decimal(categories["transport"]["percentage"]) == Decimal("50.00")
    assert categories["transport"]["expense_count"] == 1

def test_get_budget_statistics_with_different_currencies(
    client,
    auth_headers
):
    trip = create_trip(client, auth_headers)
    trip_id = trip["id"]

    create_expense(
        client,
        auth_headers,
        trip_id,
        amount="100.00",
        currency="EUR",
        category="food"
    )

    create_expense(
        client,
        auth_headers,
        trip_id,
        amount="200.00",
        currency="USD",
        category="shopping"
    )

    response = client.get(
        f"/trips/{trip_id}/expenses/statistics",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_expenses_count"] == 2
    assert len(data["currencies"]) == 2

    currencies = {
        item["currency"]: item
        for item in data["currencies"]
    }

    assert Decimal(currencies["EUR"]["total_amount"]) == Decimal("100.00")
    assert Decimal(currencies["USD"]["total_amount"]) == Decimal("200.00")

def test_get_empty_budget_statistics(client, auth_headers):
    trip = create_trip(client, auth_headers)

    response = client.get(
        f"/trips/{trip['id']}/expenses/statistics",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["currencies"] == []
    assert data["total_expenses_count"] == 0

def test_cannot_get_budget_statistics_for_another_users_trip(
    client,
    auth_headers
):
    trip = create_trip(client, auth_headers)
    second_user_headers = create_second_user(client)

    response = client.get(
        f"/trips/{trip['id']}/expenses/statistics",
        headers=second_user_headers
    )

    assert response.status_code == 404