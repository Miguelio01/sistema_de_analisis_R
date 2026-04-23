import os
import pandas as pd
from dotenv import load_dotenv
import sys

# Asegurar visibilidad de src
sys.path.append(os.path.join(os.getcwd(), "src"))

from infrastructure.excel_repository import ExcelRepository
from infrastructure.llm_factory import LLMProviderFactory
from infrastructure.ai_engine import AIEngine
from application.insight_service import InsightService

load_dotenv()

def test():
    print("Testing Insight Generation...")
    data_path = "data/operations_data.xlsx"
    if not os.path.exists(data_path):
        print(f"Data not found at {data_path}")
        return

    excel_repo = ExcelRepository(data_path)
    df = excel_repo.load_data()
    llm = LLMProviderFactory.create_llm()
    
    # Mock obsidian repo
    class MockRepo:
        def get_relevant_context(self, q): return "No strategic data."
    
    engine = AIEngine(df, MockRepo(), llm)
    service = InsightService(df, engine)
    
    print("\n--- GENERATING REPORT ---\n")
    report = service.generate_executive_summary()
    print(report)
    
    print("\n--- GENERATING HIGHLIGHTS ---\n")
    highlights = service.get_weekly_highlights()
    print(highlights)

if __name__ == "__main__":
    test()
