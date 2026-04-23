import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class LLMProviderFactory:
    @staticmethod
    def create_llm():
        provider = os.getenv("LLM_PROVIDER", "gemini").lower()
        
        if provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                model="gemini-1.5-flash", # Bajamos a 1.5-flash que es más estable en cuota
                temperature=0,
                google_api_key=os.getenv("GOOGLE_API_KEY")
            )
        elif provider == "ollama":
            from langchain_ollama import ChatOllama
            return ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.2:1b"), temperature=0)
        return None

    @staticmethod
    def create_embeddings():
        # USAMOS EMBEDDINGS LOCALES PARA EVITAR ERROR 429
        # Esto procesa los 964 archivos en tu CPU sin gastar tokens de Google
        from langchain_community.embeddings import HuggingFaceEmbeddings
        print("[INFO] Usando motor de búsqueda local (SentenceTransformers)...")
        return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
