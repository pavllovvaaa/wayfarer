def create_second_user(client):
    user_data = {
        'email': 'second@example.com',
        'password': 'Password123'
    }

    register_response = client.post(
        '/auth/register',
        json=user_data
    )

    assert register_response.status_code == 201

    login_response = client.post(
        '/auth/login',
        data={
            'username': user_data['email'],
            'password': user_data['password']
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()['access_token']

    return {'Authorization': f'Bearer {token}'}

def test_create_trip(client, auth_headers):
    response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летняя поездка'
    }, headers=auth_headers)

    assert response.status_code == 201

    data = response.json()

    assert data['id'] is not None
    assert data['title'] == 'Отпуск'
    assert data['destination'] == 'Италия'
    assert data['start_date'] == '2027-06-01'
    assert data['end_date'] == '2027-06-10'
    assert data['description'] == 'Летняя поездка'

def test_get_trips(client, auth_headers):
    client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-01',
        'description': 'Летняя поездка'
    }, headers=auth_headers)

    response = client.get('/trips/', headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]['title'] == 'Отпуск'

def test_get_trip(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летняя поездка'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.get(f'/trips/{trip_id}', headers=auth_headers)

    assert response.status_code == 200
    assert response.json()['id'] == trip_id
    assert response.json()['title'] == 'Отпуск'

def test_update_trip(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летняя поездка'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.put(
        f'/trips/{trip_id}',
        json={
            'title': 'Новый отпуск',
            'destination': 'Франция',
            'start_date': '2027-07-01',
            'end_date': '2027-07-15',
            'description': 'Обновленная поездка'
        }, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()['title'] == 'Новый отпуск'
    assert response.json()['destination'] == 'Франция'

def test_delete_trip(client, auth_headers):
    create_response = client.post(
        '/trips/',
        json={
            'title': 'Отпуск',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Летняя поездка поездка'
        }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.delete(f'/trips/{trip_id}', headers=auth_headers)

    assert response.status_code == 204

    get_response = client.get(f'/trips/{trip_id}', headers=auth_headers)

    assert get_response.status_code == 404

def test_trip_not_found(client, auth_headers):
    response = client.get('/trips/9999', headers=auth_headers)

    assert response.status_code == 404

def test_create_trip_invalid_data(client, auth_headers):
    response = client.post(
        '/trips/',
        json={
            'title': 'A',
            'destination': 'Франция',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Летняя поездка поездка'
        }, headers=auth_headers)

    assert response.status_code == 422

def test_update_trip_not_found(client, auth_headers):
    response = client.put(
        '/trips/9999',
        json={
            'title': 'Новая поездка',
            'destination': 'Франция',
            'start_date': '2027-07-01',
            'end_date': '2027-07-10',
            'description': 'Отпуск'
        }, headers=auth_headers)

    assert response.status_code == 404

def test_delete_trip_not_found(client, auth_headers):
    response = client.delete('/trips/9999', headers=auth_headers)

    assert response.status_code == 404

def test_get_trips_by_destination(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title':'Отпуск в Италии',
        'destination':'Италия',
        'start_date':'2027-06-01',
        'end_date':'2027-06-10',
        'description':'Поездка в Рио'
    }, headers=auth_headers)

    client.post('/trips/', json={
        'title': 'Отпуск во Франции',
        'destination': 'Франция',
        'start_date': '2027-07-01',
        'end_date': '2027-07-10',
        'description': 'Поездка в Париж'
    }, headers=auth_headers)

    response = client.get('/trips/?destination=Италия', headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]['destination']=='Италия'

def test_get_trips_by_date_range(client, auth_headers):
    client.post('/trips/', json={
        'title': 'Летняя поездка',
        'destination': 'Италия',
        'start_date': '2027-06-15',
        'end_date': '2027-06-25',
        'description': 'Отпуск'
    }, headers=auth_headers)

    client.post('/trips/', json={
        'title': 'Зимняя поездка',
        'destination': 'Франция',
        'start_date': '2027-12-25',
        'end_date': '2027-12-25',
        'description': 'Зимний отпуск'
    }, headers=auth_headers)

    response = client.get(
        '/trips/?start_date_from=2027-06-01&start_date_to=2027-08-31',
        headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]['title']=='Летняя поездка'

def test_get_trips_with_pagination(client, auth_headers):
    for i in range(5):
        client.post('/trips/', json={
            'title': f'Поездка {i+1}',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Тестовая поездка'
        }, headers=auth_headers)

    response = client.get(
        '/trips/?limit=2&skip=2',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]['title'] == 'Поездка 3'
    assert response.json()[1]['title'] == 'Поездка 4'

def test_get_trips_invalid_pagination(client, auth_headers):
    response_limit_zero = client.get(
        '/trips/?limit=0',
        headers=auth_headers
    )

    response_limit_too_large = client.get(
        '/trips/?limit=101',
        headers=auth_headers
    )
    response_skip_nagative = client.get(
        '/trips/?skip=-1',
        headers=auth_headers
    )

    assert response_limit_zero.status_code == 422
    assert response_limit_too_large.status_code == 422
    assert response_skip_nagative.status_code == 422

def test_get_trips_sorted_by_date(client, auth_headers):
    client.post('/trips/', json={
        'title': 'Летняя поездка',
        'destination': 'Италия',
        'start_date': '2027-06-15',
        'end_date': '2027-06-25',
        'description': 'Лето'
    }, headers=auth_headers)

    client.post('/trips/', json={
        'title': 'Зимняя поездка',
        'destination': 'Франция',
        'start_date': '2027-01-10',
        'end_date': '2027-01-20',
        'description': 'Зима'
    }, headers=auth_headers)

    client.post('/trips/', json={
        'title': 'Осенняя поездка',
        'destination': 'Германия',
        'start_date': '2027-09-05',
        'end_date': '2027-09-15',
        'description': 'Осень'
    }, headers=auth_headers)

    response = client.get(
        '/trips/?sort_by=start_date&sort_order=asc',
        headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 3
    assert response.json()[0]['title'] =='Зимняя поездка'
    assert response.json()[1]['title'] == 'Летняя поездка'
    assert response.json()[2]['title'] == 'Осенняя поездка'

def test_get_trips_sorted_by_destination(client, auth_headers):
    destinations=['Франция', 'Германия', 'Италия']

    for destination in destinations:
        client.post('/trips/', json={
            'title': f'Поездка в {destination}',
            'destination': destination,
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отпуск'
        }, headers=auth_headers)

    response = client.get(
        '/trips/?sort_by=destination&sort_order=asc',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert [trip['destination'] for trip in response.json()] == [
        'Германия','Италия','Франция'
    ]

def test_get_trips_sorted_by_title_desc(client, auth_headers):
    titles=['Alpha','Charlie','Bravo']

    for title in titles:
        client.post('/trips/', json={
            'title': title,
            'destination': 'Italy',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отпуск'
        }, headers=auth_headers)

    response = client.get(
        '/trips/?sort_by=title&sort_order=desc',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert [trip['title'] for trip in response.json()] == [
        'Charlie','Bravo','Alpha'
    ]

def test_search_trips(client, auth_headers):
    trips = [
        {
            'title': 'Италия - мечта',
            'destination': 'Франция',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Летний отдых'
        },
        {
            'title': 'Летний отпуск',
            'destination': 'Италия',
            'start_date': '2027-07-01',
            'end_date': '2027-07-10',
            'description': 'Море и солнце'
        },
        {
            'title': 'Большое путешествие',
            'destination': 'Германия',
            'start_date': '2027-08-01',
            'end_date': '2027-08-10',
            'description': 'Хочу посетить Италию'
        },
        {
            'title': 'Зимний отдых',
            'destination': 'Норвегия',
            'start_date': '2027-01-01',
            'end_date': '2027-01-10',
            'description': 'Снежные горы'
        }]

    for trip in trips:
        client.post('/trips/', json=trip, headers=auth_headers)

    response = client.get(
        '/trips/?search=Итал',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 3

def test_search_trips_with_destination_filter(client, auth_headers):
    trips=[
        {
            'title': 'Летняя поездка',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отдых у моря'
        },
        {
            'title': 'Зимняя поездка',
            'destination': 'Италия',
            'start_date': '2027-01-01',
            'end_date': '2027-01-10',
            'description': 'Снежные горы'
        },
        {
            'title': 'Летний отпуск',
            'destination': 'Франция',
            'start_date': '2027-07-01',
            'end_date': '2027-07-10',
            'description': 'Пляжный отпуск'
        }]

    for trip in trips:
        client.post('/trips/', json=trip, headers=auth_headers)

    response = client.get(
        '/trips/?search=Лет&destination=Италия',
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]['title']=='Летняя поездка'

def test_get_trips_only_current_user(client, auth_headers):
    client.post('/trips/', json={
        'title': 'Поездка первого пользователя',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Первая поездка'
    }, headers=auth_headers)

    second_auth_headers = create_second_user(client)

    response = client.get(
        '/trips/',
        headers=second_auth_headers
    )

    assert response.status_code == 200
    assert response.json() == []

def test_get_other_users_trip(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Моя поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летний отпуск'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    second_auth_headers = create_second_user(client)

    response = client.get(
        f'/trips/{trip_id}',
        headers=second_auth_headers
    )

    assert response.status_code == 404

def test_update_other_users_trip(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Моя поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летний отпуск'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    second_auth_headers = create_second_user(client)

    response = client.put(
        f'/trips/{trip_id}',
        json={
            'title': 'Чужая поездка',
            'destination': 'Франция',
            'start_date': '2027-07-01',
            'end_date': '2027-07-10',
            'description': 'Попытка изменить поездку'
        },
        headers=second_auth_headers
    )

    assert response.status_code == 404

def test_delete_other_users_trip(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Моя поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летний отпуск'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    second_auth_headers = create_second_user(client)

    response = client.delete(
        f'/trips/{trip_id}',
        headers=second_auth_headers
    )

    assert response.status_code == 404

    # Проверяем, что поездка осталась у первого пользователя
    get_response = client.get(
        f'/trips/{trip_id}',
        headers=auth_headers
    )

    assert get_response.status_code == 200

def test_create_trip_without_auth(client):
    response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летняя поездка'
    })

    assert response.status_code == 401

def test_create_trip_with_end_date_before_start_date(client, auth_headers):
    response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-10',
        'end_date': '2027-06-05',
        'description': 'Летняя поездка'
    }, headers=auth_headers)

    assert response.status_code == 422

def test_create_trip_with_same_start_and_end_date(client, auth_headers):
    response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-10',
        'end_date': '2027-06-10',
        'description': 'Поездка на один день'
    }, headers=auth_headers)

    assert response.status_code == 201

def test_get_trips_invalid_date_range(client, auth_headers):
    response = client.get(
        '/trips/?start_date_from=2027-12-01&start_date_to=2027-06-01',
        headers=auth_headers
    )

    assert response.status_code == 422

def test_patch_trip_title(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Старое название',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летняя поездка'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.patch(
        f'/trips/{trip_id}',
        json={
            'title': 'Новое название'
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()['title'] == 'Новое название'
    assert response.json()['destination'] == 'Италия'
    assert response.json()['description'] == 'Летняя поездка'

def test_patch_trip_multiple_fields(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Старое название',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Старое описание'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.patch(
        f'/trips/{trip_id}',
        json={
            'title': 'Новое название',
            'destination': 'Франция'
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()['title'] == 'Новое название'
    assert response.json()['destination'] == 'Франция'
    assert response.json()['description'] == 'Старое описание'

def test_patch_trip_clear_description(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Старое описание'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.patch(
        f'/trips/{trip_id}',
        json={
            'description': None
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()['description'] is None

def test_patch_trip_empty_data(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.patch(
        f'/trips/{trip_id}',
        json={},
        headers=auth_headers
    )

    assert response.status_code == 422
    assert response.json()['detail'] == 'At least one field must be provided'

def test_patch_trip_invalid_date_range(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.patch(
        f'/trips/{trip_id}',
        json={
            'start_date': '2027-06-15'
        },
        headers=auth_headers
    )

    assert response.status_code == 422
    assert response.json()['detail'] == (
        'End date cannot be earlier than start date'
    )

def test_patch_trip_null_title(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.patch(
        f'/trips/{trip_id}',
        json={
            'title': None
        },
        headers=auth_headers
    )

    assert response.status_code == 422
    assert response.json()['detail'] == 'title cannot be null'

def test_patch_trip_not_found(client, auth_headers):
    response = client.patch(
        '/trips/99999',
        json={
            'title': 'Новое название'
        },
        headers=auth_headers
    )

    assert response.status_code == 404
    assert response.json()['detail'] == 'Trip not found'

def test_patch_trip_other_user(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Моя поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    second_user_headers = create_second_user(client)

    response = client.patch(
        f'/trips/{trip_id}',
        json={
            'title': 'Чужое название'
        },
        headers=second_user_headers
    )

    assert response.status_code == 404
    assert response.json()['detail'] == 'Trip not found'

def test_patch_trip_unauthorized(client):
    response = client.patch(
        '/trips/1',
        json={
            'title': 'Новое название'
        }
    )

    assert response.status_code == 401

def test_patch_trip_invalid_title(client, auth_headers):
    create_response = client.post('/trips/', json={
        'title': 'Поездка',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10'
    }, headers=auth_headers)

    trip_id = create_response.json()['id']

    response = client.patch(
        f'/trips/{trip_id}',
        json={
            'title': 'А'
        },
        headers=auth_headers
    )

    assert response.status_code == 422

def test_viewer_can_get_shared_trip(client, auth_headers):
    trip = client.post(
        '/trips/',
        json={
            'title': 'Совместная поездка',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отпуск'
        },
        headers=auth_headers
    ).json()

    second_user_headers = create_second_user(client)

    add_response = client.post(
        f'/trips/{trip["id"]}/members/',
        json={
            'user_id': 2,
            'role': 'viewer'
        },
        headers=auth_headers
    )

    assert add_response.status_code == 201

    response = client.get(
        f'/trips/{trip["id"]}',
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert response.json()['title'] == 'Совместная поездка'

def test_viewer_cannot_update_shared_trip(client, auth_headers):
    trip = client.post(
        '/trips/',
        json={
            'title': 'Совместная поездка',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отпуск'
        },
        headers=auth_headers
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f'/trips/{trip["id"]}/members/',
        json={
            'user_id': 2,
            'role': 'viewer'
        },
        headers=auth_headers
    )

    response = client.patch(
        f'/trips/{trip["id"]}',
        json={'title': 'Новое название'},
        headers=second_user_headers
    )

    assert response.status_code == 403

def test_viewer_cannot_delete_shared_trip(client, auth_headers):
    trip = client.post(
        '/trips/',
        json={
            'title': 'Совместная поездка',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отпуск'
        },
        headers=auth_headers
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f'/trips/{trip["id"]}/members/',
        json={
            'user_id': 2,
            'role': 'viewer'
        },
        headers=auth_headers
    )

    response = client.delete(
        f'/trips/{trip["id"]}',
        headers=second_user_headers
    )

    assert response.status_code == 403

def test_editor_can_update_shared_trip(client, auth_headers):
    trip = client.post(
        '/trips/',
        json={
            'title': 'Совместная поездка',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отпуск'
        },
        headers=auth_headers
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f'/trips/{trip["id"]}/members/',
        json={
            'user_id': 2,
            'role': 'editor'
        },
        headers=auth_headers
    )

    response = client.patch(
        f'/trips/{trip["id"]}',
        json={'title': 'Изменённая поездка'},
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert response.json()['title'] == 'Изменённая поездка'

def test_editor_cannot_delete_shared_trip(client, auth_headers):
    trip = client.post(
        '/trips/',
        json={
            'title': 'Совместная поездка',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отпуск'
        },
        headers=auth_headers
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f'/trips/{trip["id"]}/members/',
        json={
            'user_id': 2,
            'role': 'editor'
        },
        headers=auth_headers
    )

    response = client.delete(
        f'/trips/{trip["id"]}',
        headers=second_user_headers
    )

    assert response.status_code == 403

def test_member_can_see_shared_trip_in_trip_list(client, auth_headers):
    trip = client.post(
        '/trips/',
        json={
            'title': 'Совместная поездка',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Отпуск'
        },
        headers=auth_headers
    ).json()

    second_user_headers = create_second_user(client)

    client.post(
        f'/trips/{trip["id"]}/members/',
        json={
            'user_id': 2,
            'role': 'viewer'
        },
        headers=auth_headers
    )

    response = client.get(
        '/trips/',
        headers=second_user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]['id'] == trip['id']