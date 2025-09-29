# Real-time E-commerce Herd Behavior Alerter

A real-time system to detect sudden spikes in product activity (herd behavior) in e-commerce, providing instant alerts and dashboards for marketing teams.

## Prerequisites

- Docker and Docker Compose
- Node.js and npm
- Python 3.8+

## How to Run

### 1. Start Kafka and Zookeeper
```
docker-compose up -d
```

### 2. Run Backend (FastAPI)
```
cd backend
pip install -r requirements.txt
python -m uvicorn tracker_server:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Run Stream Processor (Faust)
```
cd backend
faust -A stream_processor worker -l info
```

### 4. Run React Frontend
```
cd frontend
npm install
npm start
```
Opens at http://localhost:3000

### 5. Run Streamlit Dashboard
```
cd frontend
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Opens at http://localhost:8501

## Notes

- Ensure Kafka is running before backend and processor.
- Stop services: Ctrl+C in terminals, `docker-compose down` for Kafka.
