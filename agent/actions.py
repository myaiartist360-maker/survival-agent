import random

ACTIONS = ["write_blog", "freelance_work", "crypto_trade", "idle"]

def execute_action(action: str) -> float:
    """Returns the profit/loss for the selected action."""
    if action == "write_blog":
        return float(random.randint(2, 5))
    elif action == "freelance_work":
        return float(random.randint(3, 8))
    elif action == "crypto_trade":
        return float(random.randint(-5, 10))
    elif action == "idle":
        return -2.0
    else:
        # Fallback if LLM halluciantes
        return -1.0
