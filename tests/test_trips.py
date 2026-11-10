def test_create_trip(client):
    response = client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-01-06',
        'end_date': '2027-10-06',
        'description': 'Летняя поездка'
    })
    assert response.status_code == 201

    data = response.json()

    assert data['id'] is not None
    assert data['title'] == 'Отпуск'
    assert data['destination'] == 'Италия'
    assert data['start_date'] == '2027-01-06'
    assert data['end_date'] == '2027-10-06'
    assert data['description'] == 'Летняя поездка'

def test_get_trips(client):
    client.post('/trips/', json={
        'title': 'Отпуск',
        'destination': 'Италия',
        'start_date': '2027-01-06',
        'end_date': '2027-10-06',
        'description': 'Летняя поездка'
    })

    response = client.get('/trips/')

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]['title'] == 'Отпуск'
    assert data[0]['destination'] == 'Италия'