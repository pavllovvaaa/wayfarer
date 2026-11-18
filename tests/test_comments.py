from tests.test_favorites import create_test_trip


def test_create_comment(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    response = client.post(
        f'/comments/{trip_id}',
        json={'text': 'Очень интересное путешествие!'},
        headers=auth_headers
    )

    assert response.status_code == 201

    data = response.json()

    assert data['text'] == 'Очень интересное путешествие!'
    assert data['trip_id'] == trip_id
    assert data['user_id'] == 1
    assert 'id' in data
    assert 'created_at' in data


def test_create_comment_trip_not_found(client, auth_headers):
    response = client.post(
        '/comments/999',
        json={'text': 'Мой комментарий'},
        headers=auth_headers
    )

    assert response.status_code == 404


def test_get_comments(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    client.post(
        f'/comments/{trip_id}',
        json={'text': 'Первый комментарий'},
        headers=auth_headers
    )

    client.post(
        f'/comments/{trip_id}',
        json={'text': 'Второй комментарий'},
        headers=auth_headers
    )

    response = client.get(
        f'/comments/{trip_id}',
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]['text'] == 'Первый комментарий'
    assert data[1]['text'] == 'Второй комментарий'


def test_get_comments_empty(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    response = client.get(
        f'/comments/{trip_id}',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_comments_trip_not_found(client, auth_headers):
    response = client.get(
        '/comments/999',
        headers=auth_headers
    )

    assert response.status_code == 404


def test_update_comment(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    create_response = client.post(
        f'/comments/{trip_id}',
        json={'text': 'Старый текст'},
        headers=auth_headers
    )

    comment_id = create_response.json()['id']

    response = client.put(
        f'/comments/{comment_id}',
        json={'text': 'Обновлённый текст'},
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()['text'] == 'Обновлённый текст'


def test_update_comment_not_found(client, auth_headers):
    response = client.put(
        '/comments/999',
        json={'text': 'Новый текст'},
        headers=auth_headers
    )

    assert response.status_code == 404


def test_delete_comment(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    create_response = client.post(
        f'/comments/{trip_id}',
        json={'text': 'Комментарий для удаления'},
        headers=auth_headers
    )

    comment_id = create_response.json()['id']

    response = client.delete(
        f'/comments/{comment_id}',
        headers=auth_headers
    )

    assert response.status_code == 204

def test_delete_comment_not_found(client, auth_headers):
    response = client.delete(
        '/comments/999',
        headers=auth_headers
    )

    assert response.status_code == 404

def test_create_comment_empty_text(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    response = client.post(
        f'/comments/{trip_id}',
        json={'text': ''},
        headers=auth_headers
    )

    assert response.status_code == 422

def test_create_comment_too_long_text(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    response = client.post(
        f'/comments/{trip_id}',
        json={'text': 'A' * 2001},
        headers=auth_headers
    )

    assert response.status_code == 422

def test_update_comment_empty_text(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    create_response = client.post(
        f'/comments/{trip_id}',
        json={'text': 'Исходный комментарий'},
        headers=auth_headers
    )

    comment_id = create_response.json()['id']

    response = client.put(
        f'/comments/{comment_id}',
        json={'text': ''},
        headers=auth_headers
    )

    assert response.status_code == 422

def test_update_comment_too_long_text(client, auth_headers):
    trip_id = create_test_trip(client, auth_headers)

    create_response = client.post(
        f'/comments/{trip_id}',
        json={'text': 'Исходный комментарий'},
        headers=auth_headers
    )

    comment_id = create_response.json()['id']

    response = client.put(
        f'/comments/{comment_id}',
        json={'text': 'A' * 2001},
        headers=auth_headers
    )

    assert response.status_code == 422