"""
Tests for medical report endpoints.
"""
import io

from fastapi.testclient import TestClient


# Minimal valid PDF bytes (a 1-page PDF with "TEST" text)
# We use a fake file to test upload validation and analysis pipeline endpoints
# without needing real OCR in the test suite.
MINIMAL_PDF = (
    b"%PDF-1.4\n"
    b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
    b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\n"
    b"xref\n0 4\n0000000000 65535 f \n0000000009 00000 n \n"
    b"0000000052 00000 n \n0000000101 00000 n \ntrailer<</Size 4/Root 1 0 R>>\n"
    b"startxref\n164\n%%EOF"
)


class TestReportUpload:
    """Test report upload endpoint."""

    def test_upload_report_success(self, client: TestClient, auth_headers: dict):
        """Upload a minimal PDF succeeds."""
        files = {"file": ("sample_lab.pdf", io.BytesIO(MINIMAL_PDF), "application/pdf")}
        response = client.post(
            "/api/v1/reports/upload",
            headers=auth_headers,
            files=files,
            data={"report_type": "lab"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["original_filename"] == "sample_lab.pdf"
        assert data["report_type"] == "lab"
        assert data["status"] == "uploaded"
        assert data["mime_type"] == "application/pdf"

    def test_upload_unsupported_type(self, client: TestClient, auth_headers: dict):
        """Uploading a non-supported file type fails."""
        files = {"file": ("test.txt", io.BytesIO(b"hello"), "text/plain")}
        response = client.post(
            "/api/v1/reports/upload",
            headers=auth_headers,
            files=files,
        )
        assert response.status_code == 400
        assert "unsupported" in response.json()["detail"].lower()

    def test_upload_empty_file(self, client: TestClient, auth_headers: dict):
        """Uploading an empty file fails."""
        files = {"file": ("empty.pdf", io.BytesIO(b""), "application/pdf")}
        response = client.post(
            "/api/v1/reports/upload",
            headers=auth_headers,
            files=files,
        )
        assert response.status_code == 400

    def test_upload_no_auth(self, client: TestClient):
        """Uploading without auth fails."""
        files = {"file": ("test.pdf", io.BytesIO(MINIMAL_PDF), "application/pdf")}
        response = client.post("/api/v1/reports/upload", files=files)
        assert response.status_code in [401, 403]


class TestReportList:
    """Test report list endpoint."""

    def test_list_reports_empty(self, client: TestClient, auth_headers: dict):
        """List reports for a fresh user is empty."""
        response = client.get("/api/v1/reports", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_reports_after_upload(self, client: TestClient, auth_headers: dict):
        """List shows uploaded reports."""
        files = {"file": ("sample.pdf", io.BytesIO(MINIMAL_PDF), "application/pdf")}
        client.post(
            "/api/v1/reports/upload",
            headers=auth_headers,
            files=files,
        )

        response = client.get("/api/v1/reports", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_list_no_auth(self, client: TestClient):
        """List without auth fails."""
        response = client.get("/api/v1/reports")
        assert response.status_code in [401, 403]


class TestReportGetDelete:
    """Test get and delete report endpoints."""

    def test_get_report(self, client: TestClient, auth_headers: dict):
        """Get a specific report."""
        files = {"file": ("sample.pdf", io.BytesIO(MINIMAL_PDF), "application/pdf")}
        upload = client.post(
            "/api/v1/reports/upload",
            headers=auth_headers,
            files=files,
        )
        report_id = upload.json()["id"]

        response = client.get(f"/api/v1/reports/{report_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["id"] == report_id

    def test_get_nonexistent_report(self, client: TestClient, auth_headers: dict):
        """Get a report that doesn't exist returns 404."""
        response = client.get("/api/v1/reports/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_delete_report(self, client: TestClient, auth_headers: dict):
        """Delete a report."""
        files = {"file": ("sample.pdf", io.BytesIO(MINIMAL_PDF), "application/pdf")}
        upload = client.post(
            "/api/v1/reports/upload",
            headers=auth_headers,
            files=files,
        )
        report_id = upload.json()["id"]

        response = client.delete(f"/api/v1/reports/{report_id}", headers=auth_headers)
        assert response.status_code == 204

        # Verify it's gone
        get_response = client.get(f"/api/v1/reports/{report_id}", headers=auth_headers)
        assert get_response.status_code == 404