from dotenv import load_dotenv
import os
from google import genai

load_dotenv()  # .env を読み込む
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="こんにちは"
)
print(response.text)