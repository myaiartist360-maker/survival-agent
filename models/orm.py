import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from models.database import Base

class AgentState(Base):
    __tablename__ = "agent_state"
    id = Column(Integer, primary_key=True, index=True)
    money = Column(Float, default=10.0)
    step_count = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.datetime.utcnow)

class Log(Base):
    __tablename__ = "logs"
    id = Column(Integer, primary_key=True, index=True)
    action = Column(String, index=True)
    profit = Column(Float)
    resulting_money = Column(Float)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
