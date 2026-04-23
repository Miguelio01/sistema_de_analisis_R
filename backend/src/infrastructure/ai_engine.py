import os
import pandas as pd
from typing import Annotated, TypedDict, List, Dict, Tuple
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_experimental.utilities import PythonREPL

class AIEngine:
    def __init__(self, df: pd.DataFrame, obsidian_repo, llm_instance, initial_summary: str = ""):
        self.llm = llm_instance
        self.df = df
        self.obsidian_repo = obsidian_repo
        self.initial_summary = initial_summary
        self.repl = PythonREPL()

    def _get_obsidian_context(self, query: str) -> str:
        try:
            obsidian_info = self.obsidian_repo.get_relevant_context(query)
            if obsidian_info and "No se encontraron" not in obsidian_info:
                return obsidian_info
        except: pass
        return ""

    def query(self, user_question: str) -> Tuple[str, bool, str, Dict]:
        knowledge_context = self._get_obsidian_context(user_question)
        
        # PROMPT OPTIMIZADO PARA LLAMA 3.2 3B
        full_prompt = f"""
        Eres el Analista Principal de Rappi. Responde la pregunta usando el conocimiento de Obsidian.
        
        CONTEXTO DE OBSIDIAN:
        {knowledge_context}
        
        REGLAS:
        1. Responde en ESPAÑOL.
        2. Si la respuesta está en el contexto de Obsidian, úsala directamente.
        3. Genera tablas Markdown para métricas.
        4. Sé breve y profesional.
        
        PREGUNTA: {user_question}
        """
        
        try:
            response = self.llm.invoke([HumanMessage(content=full_prompt)])
            ans = response.content
            
            new_summary = self.initial_summary
            if not self.initial_summary or self.initial_summary == "Nueva Conversación":
                new_summary = user_question[:40] + "..."
            
            return ans.replace("[MILESTONE]", "").strip(), "[MILESTONE]" in ans, new_summary, {
                "engine": "Rappi-Local-Llama-V5",
                "model": "Llama-3.2-3B"
            }
            
        except Exception as e:
            print(f"❌ Error Ollama: {e}")
            return "El modelo local está tardando en responder. Por favor, simplifica la pregunta.", False, self.initial_summary, {}
