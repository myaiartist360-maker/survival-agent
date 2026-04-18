import datetime
from sqlalchemy.orm import Session
from models import orm

def get_or_create_state(db: Session) -> orm.AgentState:
    state = db.query(orm.AgentState).first()
    if not state:
        state = orm.AgentState(money=10.0, step_count=0)
        db.add(state)
        db.commit()
        db.refresh(state)
    return state

def reset_state(db: Session):
    db.query(orm.AgentState).delete()
    db.query(orm.Log).delete()
    db.commit()
    return get_or_create_state(db)

def deduct_cost(db: Session, cost: float = 1.0):
    state = get_or_create_state(db)
    state.money -= cost
    state.step_count += 1
    state.last_updated = datetime.datetime.utcnow()
    db.commit()
    db.refresh(state)
    return state

def add_log_and_profit(db: Session, action: str, profit: float):
    state = get_or_create_state(db)
    state.money += profit
    state.last_updated = datetime.datetime.utcnow()
    log = orm.Log(
        action=action,
        profit=profit,
        resulting_money=state.money
    )
    db.add(log)
    db.commit()
    db.refresh(state)
    return state

def get_logs(db: Session, limit: int = 50):
    return db.query(orm.Log).order_by(orm.Log.timestamp.desc()).limit(limit).all()
