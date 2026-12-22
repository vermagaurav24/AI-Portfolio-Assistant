
from app.services.llm_service import generate_response


# question = "Explain what an LLM is in simple words."

answer = generate_response(
    "How many years of experience does the portfolio owner have?"
)

print(answer)

# print("\nUser:")
# print(question)

# print("\nAI Assistant:")
# print(answer)
