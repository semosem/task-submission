"""
    This module contains tests for basic test case behaviour.
"""


def test_system_ping(client, init_database):
    """Validate that the system API is configured correctly and is up and running"""
    with client:
        response = client.get("/v1.0/system/ping")
        assert response.status_code == 200


def test_admin_user(client, init_database):
    """Validate that the system admin user is created and it is possible to login"""
    with client:
        response = client.post("/v1.0/auth/login", json={"email": "admin@truemedinc.com", "password": "password"})
        assert response.status_code == 200
        assert response.json.get("data") is not None
        data = response.json.get("data")
        assert data.get("user") is not None
        user = data.get("user")
        assert user.get("authentication_token") is not None
        assert user.get("name") == "Admin"
        assert user.get("organization_id") is None  # Super Admin is not part of an organization
        assert user.get("role") is not None
        roles = user.get("role")
        assert roles[0] == "admin"
