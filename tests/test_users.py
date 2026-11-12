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
