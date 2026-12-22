from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "backend is running successfully"


def test_get_profile():
    response = client.get("/portfolio/profile")

    assert response.status_code == 200

    data = response.json()

    assert "name" in data
    assert "role" in data
    assert "location" in data
    assert "summary" in data


def test_get_skills():
    response = client.get("/portfolio/skills")

    assert response.status_code == 200
    assert "skills" in response.json()
    assert isinstance(response.json()["skills"], list)


def test_get_projects():
    response = client.get("/portfolio/projects")

    assert response.status_code == 200
    assert "projects" in response.json()
    assert isinstance(response.json()["projects"], list)


def test_get_experience():
    response = client.get("/portfolio/experience")

    assert response.status_code == 200
    assert "experience" in response.json()
    assert isinstance(response.json()["experience"], list)