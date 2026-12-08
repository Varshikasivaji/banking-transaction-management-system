import pytest
from banking import create_app

@pytest.fixture()
def app(tmp_path):
    database = tmp_path / "test.sqlite"
    app = create_app({
        "TESTING": True,
        "DATABASE": str(database),
        "SECRET_KEY": "test-secret",
    })
    yield app

@pytest.fixture()
def client(app):
    return app.test_client()
