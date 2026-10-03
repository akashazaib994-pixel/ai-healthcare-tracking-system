"""
Tests for authentication endpoints.
"""
from fastapi.testclient import TestClient


class TestRegistration:
    """Test user registration."""

    def test_register_success(self, client: TestClient, sample_user_data: dict):
        """Register a new user successfully."""
        response = client.post("/api/v1/auth/register", json=sample_user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["user"]["email"] == sample_user_data["email"]
        assert data["user"]["full_name"] == sample_user_data["full_name"]
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_register_duplicate_email(
        self, client: TestClient, sample_user_data: dict
    ):
        """Registering with the same email should fail."""
        client.post("/api/v1/auth/register", json=sample_user_data)
        response = client.post("/api/v1/auth/register", json=sample_user_data)
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    def test_register_weak_password(self, client: TestClient):
        """Password without digit should fail."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "weak@example.com",
                "password": "NoDigitsHere",
                "full_name": "Weak User",
            },
        )
        assert response.status_code == 422

    def test_register_short_password(self, client: TestClient):
        """Password under 8 characters should fail."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "short@example.com",
                "password": "Ab1",
                "full_name": "Short User",
            },
        )
        assert response.status_code == 422

    def test_register_no_email_no_phone(self, client: TestClient):
        """Must provide either email or phone."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "password": "Test1234",
                "full_name": "No Contact",
            },
        )
        assert response.status_code == 422

    def test_register_with_phone(self, client: TestClient):
        """Register with phone instead of email."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "phone": "03001234567",
                "password": "Test1234",
                "full_name": "Phone User",
            },
        )
        assert response.status_code == 201
        assert response.json()["user"]["phone"] == "03001234567"


class TestLogin:
    """Test user login."""

    def test_login_success(
        self, client: TestClient, registered_user: dict, sample_user_data: dict
    ):
        """Login with correct credentials."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_login_wrong_password(
        self, client: TestClient, registered_user: dict, sample_user_data: dict
    ):
        """Login with wrong password should fail."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": sample_user_data["email"],
                "password": "WrongPassword123",
            },
        )
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client: TestClient):
        """Login with non-existent email should fail."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "nobody@example.com",
                "password": "Test1234",
            },
        )
        assert response.status_code == 401


class TestTokenRefresh:
    """Test token refresh."""

    def test_refresh_success(self, client: TestClient, registered_user: dict):
        """Refresh with valid refresh token."""
        refresh_token = registered_user["refresh_token"]
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_refresh_invalid_token(self, client: TestClient):
        """Refresh with invalid token should fail."""
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "invalid.token.here"},
        )
        assert response.status_code == 401

    def test_refresh_with_access_token_fails(
        self, client: TestClient, registered_user: dict
    ):
        """Using access token as refresh token should fail."""
        access_token = registered_user["access_token"]
        response = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": access_token},
        )
        assert response.status_code == 401