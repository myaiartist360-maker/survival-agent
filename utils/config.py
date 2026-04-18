import json
import os
from pydantic import BaseModel, ConfigDict

CONFIG_FILE = "config.json"

class AppConfig(BaseModel):
    provider: str = "openai" # "openai", "gemini", "openrouter", "ollama"
    openai_api_key: str = ""
    gemini_api_key: str = ""
    openrouter_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"
    coinbase_api_key: str = ""
    coinbase_api_secret: str = ""
    model_name: str = "gpt-3.5-turbo"
    loop_interval: float = 5.0

    model_config = ConfigDict(extra='ignore')

def load_config() -> AppConfig:
    """Loads configuration from JSON file. Returns default if not found or invalid."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                data = json.load(f)
                return AppConfig(**data)
        except Exception as e:
            print(f"Failed to load config, using defaults: {e}")
    return AppConfig()

def save_config(config: AppConfig):
    """Saves configuration to JSON file."""
    with open(CONFIG_FILE, "w") as f:
        f.write(config.model_dump_json(indent=4))
