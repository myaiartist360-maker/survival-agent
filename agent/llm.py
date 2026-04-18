import openai
import requests
from utils.config import AppConfig
from agent.actions import ACTIONS

PROMPT = """You are an autonomous survival AI.
Your goal is to maximize money and avoid death.
Only respond with one action from the allowed list:
{actions}
"""

def decide_action(config: AppConfig, money: float, recent_logs: list) -> str:
    system_prompt = PROMPT.format(actions=", ".join(ACTIONS))
    
    logs_text = "\n".join([f"- {log.action} Resulting money: {log.resulting_money}" for log in recent_logs])
    user_prompt = f"Current Money: {money}\nRecent Actions:\n{logs_text}\n\nDecide your next action:"

    provider = config.provider.lower()

    if provider in ["openai", "openrouter", "ollama"]:
        base_url = None
        api_key = config.openai_api_key

        if provider == "openrouter":
            base_url = "https://openrouter.ai/api/v1"
            api_key = config.openrouter_api_key
        elif provider == "ollama":
            # Append /v1 to Ollama base URL to use the OpenAI compatibility endpoint
            base_url = f"{config.ollama_base_url.rstrip('/')}/v1"
            api_key = "ollama" # ollama doesn't need key
            
        client = openai.OpenAI(api_key=api_key or "sk-dummy", base_url=base_url)
        
        try:
            response = client.chat.completions.create(
                model=config.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=20
            )
            action = response.choices[0].message.content.strip().lower()
            return _parse_action(action)
        except Exception as e:
            print(f"LLM Error ({provider}): {e}")
            return "idle"
            
    elif provider == "gemini":
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{config.model_name}:generateContent?key={config.gemini_api_key}"
            payload = {
                "system_instruction": {"parts": {"text": system_prompt}},
                "contents": [{"parts": [{"text": user_prompt}]}]
            }
            res = requests.post(url, json=payload)
            res.raise_for_status()
            data = res.json()
            action = data['candidates'][0]['content']['parts'][0]['text'].strip().lower()
            return _parse_action(action)
        except Exception as e:
            print(f"LLM Error (gemini): {e}")
            return "idle"

    return "idle"

def _parse_action(raw_action: str) -> str:
    for a in ACTIONS:
        if a in raw_action:
            return a
    return "idle"
