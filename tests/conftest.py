import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.core.database import Base, get_db
from app.trips import models as trip_models
from app.trips import route_models
from app.users import models as user_models
from app.favorites import models as favorite_models
from app.comments import models as comment_models
from app.itinerary import models as itinerary_models
from app.budget import models as budget_models
from app.trip_members import models as trip_member_models
from app.trip_members import invitation_models

SQLALCHEMY_DATABASE_URL = 'sqlite://'

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool)

TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def auth_headers(client):
    user_data= {
        'email': 'test@example.com',
        'password': 'Password123'
    }
    register_response = client.post(
        '/auth/register',
        json=user_data)

    assert register_response.status_code == 201

    login_response = client.post('/auth/login', data={
        'username': user_data['email'],
        'password': user_data['password']
    })

    assert login_response.status_code == 200

    token = login_response.json()['access_token']
    return {'Authorization': f'Bearer {token}'}