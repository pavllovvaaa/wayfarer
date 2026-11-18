def create_test_trip(client, auth_headers):
    response = client.post(
        '/trips/',
        json={
            'title': 'Отпуск',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Летняя поездка'
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    return response.json()['id']


def test_add_favorite(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    response = client.post(
        f'/favorites/{trip_id}',
        headers=auth_headers
    )

    assert response.status_code == 201

    data = response.json()

    assert data['id'] is not None
    assert data['trip_id'] == trip_id
    assert data['user_id'] is not None


def test_add_favorite_duplicate(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    first_response = client.post(
        f'/favorites/{trip_id}',
        headers=auth_headers
    )

    second_response = client.post(
        f'/favorites/{trip_id}',
        headers=auth_headers
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()['detail'] == 'Trip is already in favorites'


def test_add_favorite_trip_not_found(client, auth_headers):
    response = client.post(
        '/favorites/9999',
        headers=auth_headers
    )

    assert response.status_code == 404


def test_add_favorite_another_users_trip(client, auth_headers):
    second_user = {
        'email': 'second@example.com',
        'password': 'Password123'
    }

    register_response = client.post(
        '/auth/register',
        json=second_user
    )

    assert register_response.status_code == 201

    login_response = client.post(
        '/auth/login',
        data={
            'username': second_user['email'],
            'password': second_user['password']
        }
    )

    assert login_response.status_code == 200

    second_token = login_response.json()['access_token']
    second_headers = {
        'Authorization': f'Bearer {second_token}'
    }

    trip_id = create_test_trip(client, second_headers)

    response = client.post(
        f'/favorites/{trip_id}',
        headers=auth_headers
    )

    assert response.status_code == 404


def test_get_favorites(client, auth_headers):
    first_trip_id = create_test_trip(client, auth_headers)

    second_trip_response = client.post(
        '/trips/',
        json={
            'title': 'Зимний отпуск',
            'destination': 'Франция',
            'start_date': '2027-12-01',
            'end_date': '2027-12-10',
            'description': 'Зимняя поездка'
        },
        headers=auth_headers
    )

    second_trip_id = second_trip_response.json()['id']

    client.post(
        f'/favorites/{first_trip_id}',
        headers=auth_headers
    )

    client.post(
        f'/favorites/{second_trip_id}',
        headers=auth_headers
    )

    response = client.get(
        '/favorites/',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 2

    favorite_ids = [trip['id'] for trip in response.json()]

    assert first_trip_id in favorite_ids
    assert second_trip_id in favorite_ids

def test_get_favorites_empty(client, auth_headers):
    response = client.get(
        '/favorites/',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json() == []

def test_get_favorites_only_current_user(client, auth_headers):
    first_trip_id = create_test_trip(client, auth_headers)

    client.post(
        f'/favorites/{first_trip_id}',
        headers=auth_headers
    )

    second_user = {
        'email': 'second@example.com',
        'password': 'Password123'
    }

    client.post('/auth/register', json=second_user)

    login_response = client.post(
        '/auth/login',
        data={
            'username': second_user['email'],
            'password': second_user['password']
        }
    )

    second_headers = {
        'Authorization': f"Bearer {login_response.json()['access_token']}"
    }

    second_trip_id = create_test_trip(client, second_headers)

    client.post(
        f'/favorites/{second_trip_id}',
        headers=second_headers
    )

    response = client.get(
        '/favorites/',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]['id'] == first_trip_id

def test_delete_favorite(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    client.post(
        f'/favorites/{trip_id}',
        headers=auth_headers
    )

    response = client.delete(
        f'/favorites/{trip_id}',
        headers=auth_headers
    )

    assert response.status_code == 204

    favorites_response = client.get(
        '/favorites/',
        headers=auth_headers
    )

    assert favorites_response.status_code == 200
    assert favorites_response.json() == []

def test_delete_favorite_not_found(client, auth_headers):
    response = client.delete(
        '/favorites/9999',
        headers=auth_headers
    )

    assert response.status_code == 404

def test_delete_another_users_favorite(client, auth_headers):

    trip_id = create_test_trip(client, auth_headers)

    client.post(
        f'/favorites/{trip_id}',
        headers=auth_headers
    )

    second_user = {
        'email': 'second@example.com',
        'password': 'Password123'
    }

    client.post('/auth/register', json=second_user)

    login_response = client.post(
        '/auth/login',
        data={
            'username': second_user['email'],
            'password': second_user['password']
        }
    )

    second_headers = {
        'Authorization': f"Bearer {login_response.json()['access_token']}"
    }

    response = client.delete(
        f'/favorites/{trip_id}',
        headers=second_headers
    )

    assert response.status_code == 404

    favorites_response = client.get(
        '/favorites/',
        headers=auth_headers
    )

    assert len(favorites_response.json()) == 1
    assert favorites_response.json()[0]['id'] == trip_id

def test_add_favorite_without_auth(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    response = client.post(
        f'/favorites/{trip_id}'
    )

    assert response.status_code == 401

def test_get_favorites_without_auth(client):
    response = client.get('/favorites/')

    assert response.status_code == 401

def test_delete_favorite_without_auth(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    client.post(
        f'/favorites/{trip_id}',
        headers=auth_headers
    )

    response = client.delete(
        f'/favorites/{trip_id}'
    )

    assert response.status_code == 401
