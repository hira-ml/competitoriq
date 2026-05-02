import fastapi
import groq
import bs4
import requests
from dotenv import load_dotenv
import os

load_dotenv()

print("✅ FastAPI:", fastapi.__version__)
print("✅ Groq imported successfully")
print("✅ BeautifulSoup imported successfully")
print("✅ Requests imported successfully")

key = os.getenv("GROQ_API_KEY")
if key and key != "your_groq_key_here":
    print("✅ Groq API key loaded from .env")
else:
    print("⚠️  Groq API key not set yet — update your .env file")

print("\n🔥 Phase 1 Complete! Environment is ready.")
