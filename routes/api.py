from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import get_db
from models import schemas
from services import state_manager
from agent.engine import agent_engine
from utils.config import load_config, save_config, AppConfig

router = APIRouter()

@router.get("/status", response_model=schemas.AgentStateResponse)
def get_status(db: Session = Depends(get_db)):
    state = state_manager.get_or_create_state(db)
    return {
        "money": state.money,
        "step_count": state.step_count,
        "last_updated": state.last_updated,
        "status": "Running" if agent_engine.is_running else "Stopped"
    }

@router.get("/logs", response_model=list[schemas.LogResponse])
def get_logs(db: Session = Depends(get_db)):
    logs = state_manager.get_logs(db, limit=1000)
    return logs

@router.post("/start")
def start_agent():
    return agent_engine.start()

@router.post("/stop")
def stop_agent():
    return agent_engine.stop()

@router.post("/reset")
def reset_agent(db: Session = Depends(get_db)):
    # Stop agent if running
    agent_engine.stop()
    state = state_manager.reset_state(db)
    return {"status": "reset", "money": state.money}

@router.get("/config", response_model=schemas.ConfigResponse)
def get_config():
    config = load_config()
    return config

@router.post("/config")
def update_config(config_data: AppConfig):
    save_config(config_data)
    return {"status": "success"}
