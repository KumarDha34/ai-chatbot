import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

# Configure API
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

print(f"API Key loaded: {'YES' if api_key else 'NO'}")
print("\n🔍 Listing ALL available models:\n")

# List all models that support generateContent
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"✅ {model.name}")