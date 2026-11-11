from app.core import database

def test_get_db_closes_session(monkeypatch):
    class FakeSession:
        closed = False

        def close(self):
            self.closed = True

    fake_db = FakeSession()

    monkeypatch.setattr(
        database,
        'SessionLocal',
        lambda: fake_db
    )

    db_generator = database.get_db()

    db=next(db_generator)

    assert db is fake_db

    db_generator.close()

    assert fake_db.closed is True