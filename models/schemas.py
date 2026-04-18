from pydantic import BaseModel, ConfigDict
import datetime

class AgentStateResponse(BaseModel):
    money: float
    step_count: int
    last_updated: datetime.datetime
    status: str

    model_config = ConfigDict(from_attributes=True)

class LogResponse(BaseModel):
    id: int
    action: str
    profit: float
    resulting_money: float
    timestamp: datetime.datetime

    model_config = ConfigDict(from_attributes=True)

class ConfigResponse(BaseModel):
    provider: str
    openai_api_key: str
    gemini_api_key: str
    openrouter_api_key: str
    ollama_base_url: str
    coinbase_api_key: str
    coinbase_api_secret: str
    model_name: str
    loop_interval: float
