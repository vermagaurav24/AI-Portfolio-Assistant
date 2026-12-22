import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("OPENAI_MODEL")

print("API key loaded:", bool(api_key))
print("Model:", model)