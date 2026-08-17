# AI Health Assistant Chatbot

This project provides a simple AI-powered health assistant chatbot that:

- Answers general health FAQs
- Restricts responses strictly to health-related topics
- Is optimized for fast customer service response times
- Uses FastAPI for the backend and a lightweight HTML/CSS/JavaScript frontend
- Is containerized with Docker for easy deployment

## Project Structure
```
project/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html
│   ├── static/
│   │   ├── style.css
│   │   └── script.js
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Running the Application

### With Docker Compose
```bash
docker compose up --build
```

The backend will be available at `http://localhost:8000` and the frontend at `http://localhost:3000`.

### Manual Steps
1. **Build Docker images**
   ```bash
   docker build -t health-backend backend
   docker build -t health-frontend frontend
   ```

2. **Run containers**
   ```bash
   docker run -d -p 8000:8000 --name health-backend health-backend
   docker run -d -p 3000:8000 --name health-frontend health-frontend
   ```

## Usage
Open your browser and navigate to `http://localhost:3000`. Type your health-related questions and the chatbot will respond instantly with concise, accurate answers limited to health topics.

## API Endpoints (FastAPI)
- `GET /qa` – Query the health assistant (expects JSON `{ "question": "..." }`)
- `POST /qa` – Same as GET, allows POST request

## Contributing
Feel free to open issues or submit pull requests for enhancements such as additional health domains, multilingual support, or UI improvements.