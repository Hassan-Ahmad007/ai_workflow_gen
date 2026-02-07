import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY", "AIzaSyByax9YWKaX34FmLf0Ez6GivZfhhrcHZIw"))

print("Listing available models...")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(f"MODEL NAME: {m.name}")