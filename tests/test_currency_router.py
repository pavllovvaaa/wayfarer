from decimal import Decimal
from app.budget import router as budget_router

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

def test_convert_currency_success(client, auth_headers, monkeypatch):
    trip = create_trip(client, auth_headers)

    async def mock_get_exchange_rate(from_currency, to_currency):
        assert from_currency == "USD"
        assert to_currency == "EUR"
        return Decimal("0.92")

    monkeypatch.setattr(
        budget_router,
        "get_exchange_rate",
        mock_get_exchange_rate
    )

    response = client.get(
        f"/trips/{trip['id']}/expenses/convert",
        params={
            "amount": "100",
            "from_currency": "USD",
            "to_currency": "EUR"
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert Decimal(data["original_amount"]) == Decimal("100")
    assert data["original_currency"] == "USD"
    assert Decimal(data["converted_amount"]) == Decimal("92.00")
    assert data["converted_currency"] == "EUR"
    assert Decimal(data["exchange_rate"]) == Decimal("0.92")