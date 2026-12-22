from fastapi.testclient import TestClient

from app.main import app
from app.models.chat import AIResponse
from app.routes import chat as chat_routes
from app.services import database


def test_chat_and_conversation_storage(monkeypatch, tmp_path):
    # Use a temporary database for this test
    test_db = tmp_path / "test_conversations.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)

    # Mock the Groq response
    def mock_generate_response(**kwargs):
        return AIResponse(
            answer="My main skills are Python and FastAPI.",
            suggested_questions=["Tell me about your projects."],
            category="skills",
            found_in_portfolio=True
        )

    monkeypatch.setattr(
        chat_routes,
        "generate_response_with_tools",
        mock_generate_response
    )

    with TestClient(app) as test_client:

        # Send a chat message
        response = test_client.post(
            "/chat/",
            json={
                "user_id": "test_user",
                "message": "What are your skills?",
                "history": []
            }
        )

        assert response.status_code == 200
        assert response.json()["answer"] == (
            "My main skills are Python and FastAPI."
        )

        # Retrieve saved conversation
        history_response = test_client.get(
            "/chat/history/test_user"
        )

        assert history_response.status_code == 200

        history = history_response.json()["history"]

        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"

        # Delete saved conversation
        delete_response = test_client.delete(
            "/chat/history/test_user"
        )

        assert delete_response.status_code == 200

        # Verify deletion
        final_response = test_client.get(
            "/chat/history/test_user"
        )

        assert final_response.status_code == 200
        assert final_response.json()["history"] == []