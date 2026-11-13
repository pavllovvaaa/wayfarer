def test_register_user(client):
    response = client.post(
        '/auth/register',
        json={
            'email': 'newuser@example.com',
            'password': 'Password123'
        }
    )

    assert response.status_code == 201
    assert response.json()['email'] == 'newuser@example.com'
    assert response.json()['is_active'] is True
    assert 'hashed_password' not in response.json()
    assert 'password' not in response.json()

def test_register_duplicate_email(client):
    user_data = {
        'email': 'duplicate@example.com',
        'password': 'Password123'
    }

    first_response = client.post('/auth/register', json=user_data)
    second_response = client.post('/auth/register', json=user_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()['detail'] == 'Email already registered'

def test_register_invalid_email(client):
    response = client.post(
        '/auth/register',
        json={
            'email': 'not-an-email',
            'password': 'Password123'
        }
    )

    assert response.status_code == 422

def test_register_short_password(client):
    response = client.post(
        '/auth/register',
        json={
            'email': 'short@example.com',
            'password': '123'
        }
    )

    assert response.status_code == 422

def test_login_user(client):
    client.post(
        '/auth/register',
        json={
            'email': 'login@example.com',
            'password': 'Password123'
        }
    )

    response = client.post(
        '/auth/login',
        data={
            'username': 'login@example.com',
            'password': 'Password123'
        }
    )

    assert response.status_code == 200
    assert 'access_token' in response.json()
    assert response.json()['token_type'] == 'bearer'

def test_login_wrong_password(client):
    client.post(
        '/auth/register',
        json={
            'email': 'wrongpass@example.com',
            'password': 'Password123'
        }
    )

    response = client.post(
        '/auth/login',
        data={
            'username': 'wrongpass@example.com',
            'password': 'WrongPassword123'
        }
    )

    assert response.status_code == 401
    assert response.json()['detail'] == 'Incorrect email or password'