from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routes.api import router
from models.database import engine, Base
import os

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Survival Agent API")

app.include_router(router, prefix="/api")

if not os.path.exists("static"):
    os.makedirs("static")
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
