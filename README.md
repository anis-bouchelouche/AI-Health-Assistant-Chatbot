# AI Health Assistant Chatbot

A lightweight health FAQ chatbot built with FastAPI and a static HTML/CSS/JS frontend. It filters incoming questions to health-related topics (with fuzzy matching for minor typos) before querying the OpenAI API, and runs in a single Docker container.

## Project Structure

```
├── backend/
│   ├── static/
│   │   ├── index.html
│   │   ├── script.js
│   │   └── style.css
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── docker-compose.yml
└── README.md
```

## Running Locally

### Option 1: Docker Compose

Set your OpenAI API key in the environment (or a `.env` file), then start the service:

```bash
export OPENAI_API_KEY="your-api-key"
docker compose up --build
```

Open `http://localhost:8000` in your browser.

### Option 2: Python Virtual Environment

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
export OPENAI_API_KEY="your-api-key"
uvicorn main:app --host 0.0.0.0 --port 8000
```

## API

- `GET /` — Serves the web chat interface.
- `POST /qa` — Accepts `{"question": "..."}` and returns `{"question": "...", "answer": "..."}`. Non-health questions are rejected before calling the model.

> Note: This tool is for general informational purposes only and is not a substitute for professional medical advice.
