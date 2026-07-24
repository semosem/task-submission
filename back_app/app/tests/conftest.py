import pytest

from app.main import app as flask_app, db
from app import blueprint
from app.tests.database.constructor import create_test_data


@pytest.fixture()
def app():
    """Create a new Flask app for testing."""
    app = flask_app

    # Register the API blueprint (routes) once for the test app.
    if 'api' not in app.blueprints:
        app.register_blueprint(blueprint)

    with app.app_context():
        db.drop_all()
        db.create_all()
        create_test_data()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Create a test client for the Flask app."""
    return app.test_client()


@pytest.fixture()
def runner(app):
    """Create a test runner for the Flask app."""
    return app.test_cli_runner()


@pytest.fixture(scope='function')
def init_database(app):
    with app.app_context():
        yield db
        db.session.remove()


@pytest.fixture(scope='function')
def as_super_admin(client, init_database):
    """Log in as super admin (hemmo.latvala@truemedinc.com)."""
    response = client.post("/v1.0/auth/login", json={"email": "hemmo.latvala@truemedinc.com", "password": "password"})
    assert response.status_code == 200
    return client


@pytest.fixture(scope='function')
def as_first_user(client, init_database):
    """Log in as the first admin user (admin@truemedinc.com)."""
    response = client.post("/v1.0/auth/login", json={"email": "admin@truemedinc.com", "password": "password"})
    assert response.status_code == 200
    return client


@pytest.fixture(scope='function')
def as_org_admin(client, init_database):
    """Log in as organization admin (customer.admin@truemedinc.com)."""
    response = client.post("/v1.0/auth/login", json={"email": "customer.admin@truemedinc.com", "password": "password"})
    assert response.status_code == 200
    return client


@pytest.fixture(scope='function')
def as_org_read_only(client, init_database):
    """Log in as organization read-only user (customer.readonly@truemedinc.com)."""
    response = client.post("/v1.0/auth/login", json={"email": "customer.readonly@truemedinc.com", "password": "password"})
    assert response.status_code == 200
    return client
