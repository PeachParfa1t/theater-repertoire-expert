import pytest

from app import create_app
from app.examples import BASE
from app.validation import validate_form


@pytest.fixture(scope="session")
def app():
    application = create_app()
    application.config["TESTING"] = True
    return application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def facts():
    result, errors = validate_form(BASE)
    assert not errors
    return result
