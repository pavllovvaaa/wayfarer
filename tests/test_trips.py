from urllib import response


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
    })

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