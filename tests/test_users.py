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

def test_get_current_user(client):
    client.post(
        '/auth/register',
        json={
            'email': 'me@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'me@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.get(
        '/auth/me',
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 200
    assert response.json()['email'] == 'me@example.com'
    assert 'hashed_password' not in response.json()

def test_get_current_user_without_token(client):
    response = client.get('/auth/me')

    assert response.status_code == 401

def test_get_current_user_invalid_token(client):
    response = client.get(
        '/auth/me',
        headers={'Authorization': 'Bearer invalid-token'}
    )

    assert response.status_code == 401

def test_register_long_password(client):
    response = client.post(
        '/auth/register',
        json={
            'email': 'longpass@example.com',
            'password': 'A' * 129
        }
    )

    assert response.status_code == 422

def test_get_user_profile(client):
    client.post(
        '/auth/register',
        json={
            'email': 'profile@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'profile@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.get(
        '/auth/me',
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 200
    assert response.json()['email'] == 'profile@example.com'
    assert response.json()['username'] is None
    assert response.json()['bio'] is None
    assert 'hashed_password' not in response.json()

def test_update_user_username(client):
    client.post(
        '/auth/register',
        json={
            'email': 'username@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'username@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.patch(
        '/auth/me',
        json={
            'username': 'Alina'
        },
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 200
    assert response.json()['username'] == 'Alina'
    assert response.json()['email'] == 'username@example.com'

def test_update_user_bio(client):
    client.post(
        '/auth/register',
        json={
            'email': 'bio@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'bio@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.patch(
        '/auth/me',
        json={
            'bio': 'Люблю путешествовать'
        },
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 200
    assert response.json()['bio'] == 'Люблю путешествовать'
    assert response.json()['username'] is None

def test_update_user_profile_fields(client):
    client.post(
        '/auth/register',
        json={
            'email': 'both@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'both@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.patch(
        '/auth/me',
        json={
            'username': 'Alina',
            'bio': 'Люблю путешествовать'
        },
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 200
    assert response.json()['username'] == 'Alina'
    assert response.json()['bio'] == 'Люблю путешествовать'

def test_clear_user_bio(client):
    client.post(
        '/auth/register',
        json={
            'email': 'clearbio@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'clearbio@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    client.patch(
        '/auth/me',
        json={'bio': 'Моё описание'},
        headers={'Authorization': f'Bearer {token}'}
    )

    response = client.patch(
        '/auth/me',
        json={'bio': None},
        headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == 200
    assert response.json()['bio'] is None

def test_update_user_profile_empty_data(client):
    client.post(
        '/auth/register',
        json={
            'email': 'emptyprofile@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'emptyprofile@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.patch(
        '/auth/me',
        json={},
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 422
    assert response.json()['detail'] == 'At least one field must be provided'

def test_update_user_profile_without_token(client):
    response = client.patch(
        '/auth/me',
        json={
            'username': 'Alina',
            'bio': 'Люблю путешествовать'
        }
    )

    assert response.status_code == 401

def test_update_user_profile_short_username(client):
    client.post(
        '/auth/register',
        json={
            'email': 'shortname@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'shortname@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.patch(
        '/auth/me',
        json={
            'username': 'A'
        },
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 422

def test_update_user_profile_long_username(client):
    client.post(
        '/auth/register',
        json={
            'email': 'longname@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'longname@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.patch(
        '/auth/me',
        json={
            'username': 'A' * 51
        },
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 422

def test_update_user_profile_long_bio(client):
    client.post(
        '/auth/register',
        json={
            'email': 'longbio@example.com',
            'password': 'Password123'
        }
    )

    login_response = client.post(
        '/auth/login',
        data={
            'username': 'longbio@example.com',
            'password': 'Password123'
        }
    )

    token = login_response.json()['access_token']

    response = client.patch(
        '/auth/me',
        json={
            'bio': 'A' * 501
        },
        headers={
            'Authorization': f'Bearer {token}'
        }
    )

    assert response.status_code == 422