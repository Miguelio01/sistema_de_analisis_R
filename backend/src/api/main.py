from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import os
import pandas as pd
from sqlalchemy.orm import Session
import sys
import traceback

# Asegurar visibilidad de src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.infrastructure.excel_repository import ExcelRepository
from src.infrastructure.obsidian_repository import ObsidianRepository
from src.infrastructure.ai_engine import AIEngine
from src.infrastructure.llm_factory import LLMProviderFactory
from src.infrastructure.database import init_db, ChatSession, ChatMessage, User
from src.application.insight_service import InsightService

load_dotenv()

app = FastAPI(title="Rappi Operations AI Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar Base de Datos
db_url = os.getenv("DATABASE_URL", "sqlite:///./rappi_ops.db")
SessionLocal = init_db(db_url)

# Carga de Componentes
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
data_path = os.getenv("DATA_PATH", os.path.join(BASE_DIR, "data", "operations_data.xlsx"))
vault_path = os.getenv("VAULT_PATH", os.path.join(BASE_DIR, "data", "ingestion_vault"))

_df = None
_obsidian_repo = None
_llm = None

def get_core_components():
    global _df, _obsidian_repo, _llm
    if _df is None:
        try:
            _llm = LLMProviderFactory.create_llm()
            excel_repo = ExcelRepository(data_path)
            _df = excel_repo.load_data()
            
            # Inyectamos los embeddings desde la factoría
            embeddings = LLMProviderFactory.create_embeddings()
            _obsidian_repo = ObsidianRepository(vault_path, embeddings)
            
            # Sincronizamos solo la bóveda de Obsidian
            _obsidian_repo.sync_vector_db()

            print(f"[INFO] Sistema iniciado con LLM: {type(_llm).__name__}")
        except Exception as e:
            print(f"[ERROR] Fallo en arranque de componentes: {e}")
            traceback.print_exc()
            _df = pd.DataFrame()
    return _df, _obsidian_repo, _llm

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from typing import Optional, List

class LoginRequest(BaseModel):
    username: str

class QueryRequest(BaseModel):
    question: str
    session_id: Optional[int] = None
    user_id: Optional[int] = None

@app.post("/users/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == request.username).first()
    if not user:
        user = User(username=request.username)
        db.add(user)
        db.commit()
        db.refresh(user)
    return {"id": user.id, "username": user.username}

@app.get("/users/{user_id}/sessions")
async def get_user_sessions(user_id: int, db: Session = Depends(get_db)):
    sessions = db.query(ChatSession).filter(ChatSession.user_id == user_id).order_by(ChatSession.created_at.desc()).all()
    return [{"id": s.id, "summary": s.summary or "Nueva Conversación", "created_at": s.created_at} for s in sessions]

@app.get("/sessions/{session_id}/messages")
async def get_session_messages(session_id: int, db: Session = Depends(get_db)):
    messages = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at.asc()).all()
    return [{"role": m.role, "content": m.content, "is_milestone": bool(m.is_milestone)} for m in messages]

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    
    # Borrar mensajes primero
    db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
    # Borrar la sesión
    db.delete(session)
    db.commit()
    return {"status": "deleted"}

@app.post("/query")
async def process_query(request: QueryRequest, db: Session = Depends(get_db)):
    df, repo, llm = get_core_components()
    if df.empty: 
        raise HTTPException(status_code=500, detail="Dataset no cargado o corrupto.")
        
    try:
        session_summary = ""
        db_session = None
        if request.session_id:
            db_session = db.query(ChatSession).filter(ChatSession.id == request.session_id).first()
            if db_session: 
                session_summary = db_session.summary or ""
        
        if not db_session:
            db_session = ChatSession(user_id=request.user_id)
            db.add(db_session)
            db.commit()
            db.refresh(db_session)
            request.session_id = db_session.id

        # Inyectamos el LLM configurado en el motor agnóstico
        engine = AIEngine(df, repo, llm, initial_summary=session_summary)
        answer, is_milestone, new_summary, info = engine.query(request.question)
        
        db_session.summary = new_summary
        db.add(ChatMessage(session_id=request.session_id, role="user", content=request.question))
        db.add(ChatMessage(session_id=request.session_id, role="assistant", content=answer, is_milestone=int(is_milestone)))
        db.commit()
        
        return {"answer": answer, "session_id": request.session_id, "is_milestone": is_milestone, "meta": info}
    except Exception as e:
        db.rollback()
        print(f"[CRITICAL ERROR] Fallo en /query: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal Error: {str(e)}")

@app.get("/report")
async def generate_report():
    try:
        df, repo, llm = get_core_components()
        engine_base = AIEngine(df, repo, llm)
        service = InsightService(df, engine_base)
        return {
            "executive_summary": service.generate_executive_summary(), 
            "highlights": service.get_weekly_highlights(), 
            "week": "L0W"
        }
    except Exception as e:
        print(f"[ERROR] Fallo en /report: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"status": "ready"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
