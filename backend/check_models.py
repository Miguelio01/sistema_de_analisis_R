import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

print("🔍 MODELOS DISPONIBLES EN TU API KEY:")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"LLM: {m.name}")
        if 'embedContent' in m.supported_generation_methods:
            print(f"EMBED: {m.name}")
except Exception as e:
    print(f"❌ Error listando modelos: {e}")
