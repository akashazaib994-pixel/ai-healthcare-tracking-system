"""
Tests for user and profile endpoints.
"""
from fastapi.testclient import TestClient


class TestGetCurrentUser:
    """Test GET /api/v1/users/me."""

    def test_get_me_success(
        self, client: TestClient, auth_headers: dict, sample_user_data: dict
    ):
        """Get current user with valid token."""
        response = client.get("/api/v1/users/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == sample_user_data["email"]
        assert data["full_name"] == sample_user_data["full_name"]

    def test_get_me_no_token(self, client: TestClient):
        """No token should return 401/403."""
        response = client.get("/api/v1/users/me")
        assert response.status_code in [401, 403]

    def test_get_me_invalid_token(self, client: TestClient):
        """Invalid token should return 401."""
        response = client.get(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer invalid.token.here"},
        )
        assert response.status_code == 401


class TestUpdateUser:
    """Test PUT /api/v1/users/me."""

    def test_update_full_name(self, client: TestClient, auth_headers: dict):
        """Update full name."""
        response = client.put(
            "/api/v1/users/me",
            headers=auth_headers,
            json={"full_name": "Updated Name"},
        )
        assert response.status_code == 200
        assert response.json()["full_name"] == "Updated Name"

    def test_update_language(self, client: TestClient, auth_headers: dict):
        """Update preferred language."""
        response = client.put(
            "/api/v1/users/me",
            headers=auth_headers,
            json={"preferred_language": "ur"},
        )
        assert response.status_code == 200
        assert response.json()["preferred_language"] == "ur"


class TestPatientProfile:
    """Test patient profile endpoints."""

    def test_get_profile(self, client: TestClient, auth_headers: dict):
        """Get empty patient profile."""
        response = client.get("/api/v1/users/me/profile", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] is not None
        assert data["age"] is None

    def test_update_profile(self, client: TestClient, auth_headers: dict):
        """Update medical profile."""
        response = client.put(
            "/api/v1/users/me/profile",
            headers=auth_headers,
            json={
                "age": 25,
                "gender": "male",
                "weight_kg": 70.5,
                "height_cm": 175,
                "blood_group": "O+",
                "allergies": "Penicillin",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["age"] == 25
        assert data["gender"] == "male"
        assert data["blood_group"] == "O+"
        assert data["allergies"] == "Penicillin"

    def test_update_profile_invalid_age(self, client: TestClient, auth_headers: dict):
        """Age out of range should fail."""
        response = client.put(
            "/api/v1/users/me/profile",
            headers=auth_headers,
            json={"age": 200},
        )
        assert response.status_code == 422


class TestPasswordChange:
    """Test POST /api/v1/users/me/change-password."""

    def test_change_password_success(
        self, client: TestClient, auth_headers: dict, sample_user_data: dict
    ):
        """Change password with correct current password."""
        response = client.post(
            "/api/v1/users/me/change-password",
            headers=auth_headers,
            json={
                "current_password": sample_user_data["password"],
                "new_password": "NewPass1234",
            },
        )
        assert response.status_code == 204

        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "email": sample_user_data["email"],
                "password": "NewPass1234",
            },
        )
        assert login_response.status_code == 200

    def test_change_password_wrong_current(
        self, client: TestClient, auth_headers: dict
    ):
        """Wrong current password should fail."""
        response = client.post(
            "/api/v1/users/me/change-password",
            headers=auth_headers,
            json={
                "current_password": "WrongPass123",
                "new_password": "NewPass1234",
            },
        )
        assert response.status_code == 400