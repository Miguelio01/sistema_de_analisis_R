import os
import pandas as pd
from dotenv import load_dotenv
import sys

# Asegurar visibilidad de src
sys.path.append(os.path.join(os.getcwd(), "src"))

from infrastructure.excel_repository import ExcelRepository
from infrastructure.llm_factory import LLMProviderFactory
from infrastructure.ai_engine import AIEngine

load_dotenv()

def demo_anomalia():
    print("🚀 EJEMPLO: DETECCIÓN DE ANOMALÍAS CON AGENTE PANDAS\n")
    data_path = "data/operations_data.xlsx"
    
    excel_repo = ExcelRepository(data_path)
    df = excel_repo.load_data()
    llm = LLMProviderFactory.create_llm()
    
    # Mock obsidian repo
    class MockRepo:
        def get_relevant_context(self, q): return "Estrategia: Priorizar Lead Penetration en MX."
    
    engine = AIEngine(df, MockRepo(), llm)
    
    # Pregunta de negocio compleja que requiere cálculo matemático
    pregunta = "¿Qué zonas de MX tienen una caída mayor al 5% en Lead Penetration entre L1W y L0W? Muéstrame una tabla con la diferencia."
    
    print(f"Pregunta del Usuario: {pregunta}")
    print("-" * 50)
    
    answer, is_milestone, _, _ = engine.query(pregunta)
    
    print("\nRespuesta de la IA:")
    print(answer)
    
    if is_milestone:
        print("\n🔥 [ESTO ES UN HITO CRÍTICO DETECTADO POR LA IA]")

if __name__ == "__main__":
    demo_anomalia()
