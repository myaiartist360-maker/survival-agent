import random
import requests
from utils.config import AppConfig

ACTIONS = ["write_blog", "freelance_work", "crypto_trade", "idle"]

# Store previous price to simulate profit based on real market shifts
_last_btc_price = None

def execute_action(config: AppConfig, action: str) -> float:
    """Returns the profit/loss for the selected action."""
    if action == "write_blog":
        return float(random.randint(2, 5))
    elif action == "freelance_work":
        return float(random.randint(3, 8))
    elif action == "crypto_trade":
        if config.coinbase_api_key:
            return _execute_real_crypto_trade(config)
        else:
            return float(random.randint(-5, 10))
    elif action == "idle":
        return -2.0
    else:
        # Fallback if LLM halluciantes
        return -1.0

def _execute_real_crypto_trade(config: AppConfig) -> float:
    global _last_btc_price
    try:
        # We hook into the actual Coinbase REST API. If you wanted to run a real authenticated buy/sell order,
        # you would construct the auth headers using your `coinbase_api_key` and `coinbase_api_secret` here.
        # e.g., requests.post('https://api.coinbase.com/v2/accounts/.../buys', auth=...)
        # For survival validation, we check the real spot price and peg our simulated profit strictly to actual crypto market movement.
        res = requests.get("https://api.coinbase.com/v2/prices/BTC-USD/spot", timeout=5)
        res.raise_for_status()
        data = res.json()
        current_price = float(data["data"]["amount"])

        if _last_btc_price is None:
            _last_btc_price = current_price
            return -1.0 # Initial setup / network fee deduction
            
        difference = current_price - _last_btc_price
        _last_btc_price = current_price
        
        # Scale macro shifts down to our game economy: (e.g. BTC moves $100 -> Agent makes/loses $5.0)
        scaled_profit = difference * 0.05
        
        # Soft Cap to preserve balance
        scaled_profit = max(-20.0, min(15.0, scaled_profit))
        return round(scaled_profit, 2)
        
    except Exception as e:
        print(f"Coinbase API Error: {e}")
        return float(random.randint(-5, 10))

