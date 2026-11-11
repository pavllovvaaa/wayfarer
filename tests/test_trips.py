from urllib import response


def test_create_trip(client):
    response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летняя поездка'
    })
    assert response.status_code == 201

    data = response.json()

    assert data['id'] is not None
    assert data['title'] == 'Отпуск'
    assert data['destination'] == 'Италия'
    assert data['start_date'] == '2027-06-01'
    assert data['end_date'] == '2027-06-10'
    assert data['description'] == 'Летняя поездка'

def test_get_trips(client):
    client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-01',
        'description': 'Летняя поездка'
    })

    response = client.get('/trips/')

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]['title'] == 'Отпуск'
    assert data[0]['destination'] == 'Италия'

def test_get_trip(client):
    create_response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летняя поездка'
    })

    trip_id = create_response.json()['id']

    response = client.get(f'/trips/{trip_id}')

    assert response.status_code == 200

    data = response.json()

    assert data['id'] == trip_id
    assert data['title'] == 'Отпуск'
    assert data['destination'] == 'Италия'

def test_update_trip(client):
    create_response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-06-01',
        'end_date': '2027-06-10',
        'description': 'Летняя поездка'
    })

    trip_id = create_response.json()['id']

    update_response = client.put(
        f'/trips/{trip_id}',
        json={
            'title': 'Большой отпуск',
            'destination': 'Франция',
            'start_date': '2027-07-01',
            'end_date': '2027-07-15',
            'description': 'Обновленная поездка'
        })

    assert update_response.status_code == 200

    data = update_response.json()

    assert data['id'] == trip_id
    assert data['title'] == 'Большой отпуск'
    assert data['destination'] == 'Франция'
    assert data['start_date'] == '2027-07-01'
    assert data['end_date'] == '2027-07-15'
    assert data['description'] == 'Обновленная поездка'

def test_delete_trip(client):
    create_response = client.post(
        '/trips/',
        json={
            'title': 'Отпуск',
            'destination': 'Италия',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Летняя поездка поездка'
        })

    trip_id = create_response.json()['id']

    delete_response = client.delete(f'/trips/{trip_id}')

    assert delete_response.status_code == 204

    get_response = client.get(f'/trips/{trip_id}')

    assert get_response.status_code == 404

def test_trip_not_found(client):
    response = client.get('/trips/9999')

    assert response.status_code == 404
    assert response.json()['detail'] == 'Trip not found'

def test_create_trip_invalid_data(client):
    response = client.post(
        '/trips/',
        json={
            'title': 'A',
            'destination': 'Франция',
            'start_date': '2027-06-01',
            'end_date': '2027-06-10',
            'description': 'Летняя поездка поездка'
        })

    assert response.status_code == 422

def test_update_trip_not_found(client):
    response = client.put(
        '/trips/9999',
        json={
            'title': 'Новая поездка',
            'destination': 'Франция',
            'start_date': '2027-07-01',
            'end_date': '2027-07-10',
            'description': 'Отпуск'
        })

    assert response.status_code == 404

def test_delete_trip_not_found(client):
    response = client.delete('/trips/9999')

    assert response.status_code == 404