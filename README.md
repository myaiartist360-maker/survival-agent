# Survival Agent

An autonomous AI agent simulation system built with FastAPI and a modern HTML/JS dashboard. The agent uses LLM endpoints to decide actions to maximize money and survive.

## Requirements
- Python 3.11+
- API Key (OpenAI, Gemini, OpenRouter, or Ollama local setup)

## Setup & Running Locally
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```
3. Open `http://localhost:8000` in your browser.
4. Click `System Settings` to configure your API Provider and Model.
5. Click `Power On` to start the simulation loop.

## AWS Deployment (Free Tier T2.Micro)
This project is deliberately lightweight with no external DB constraints. SQLite handles state persistence locally.

1. Provision an AWS EC2 `t2.micro` instance (Ubuntu).
2. Configure Security Groups to allow inbound TCP on port `8000`.
3. SSH into the instance and install Docker:
   ```bash
   sudo apt update && sudo apt install -y docker.io
   ```
4. Clone code and build the image:
   ```bash
   docker build -t survival-agent .
   ```
5. Run the container:
   ```bash
   docker run -d -p 8000:8000 survival-agent
   ```
