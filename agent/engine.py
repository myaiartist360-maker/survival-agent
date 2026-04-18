import asyncio
from models.database import SessionLocal
from services import state_manager
from utils.config import load_config
from agent.llm import decide_action
from agent.actions import execute_action

class AgentEngine:
    def __init__(self):
        self.is_running = False
        self.task = None

    def start(self):
        if not self.is_running:
            self.is_running = True
            self.task = asyncio.create_task(self.loop())
            return {"status": "started"}
        return {"status": "already running"}

    def stop(self):
        if self.is_running:
            self.is_running = False
            if self.task:
                self.task.cancel()
            return {"status": "stopped"}
        return {"status": "already stopped"}

    async def loop(self):
        while self.is_running:
            config = load_config()
            interval = config.loop_interval
            
            db = SessionLocal()
            try:
                # 1. Deduct cost
                state = state_manager.deduct_cost(db, cost=1.0)
                
                if state.money <= 0:
                    print("Agent died (money ran out).")
                    self.is_running = False
                    break
                
                # 2. Get recent logs
                logs = state_manager.get_logs(db, limit=5)
                
                # 3. Decide action via LLM (sync call to thread)
                action_name = await asyncio.to_thread(decide_action, config, state.money, logs)
                
                # 4. Execute action
                profit = execute_action(config, action_name)
                
                # 5. Store result
                state_manager.add_log_and_profit(db, action_name, profit)

            except Exception as e:
                print(f"Engine loop error: {e}")
            finally:
                db.close()
                
            await asyncio.sleep(interval)

agent_engine = AgentEngine()
