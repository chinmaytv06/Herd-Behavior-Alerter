# How to Run the Herd-Behavier Project

This guide provides step-by-step instructions to run the full-stack Herd-Behavier application, which includes a React frontend and a FastAPI backend with Kafka integration.

## Prerequisites
- **Docker and Docker Compose**: For running Kafka and Zookeeper.
- **Node.js and npm**: For the React frontend (version 14+ recommended).
- **Python 3.8+**: For the FastAPI backend, along with pip.

## Step-by-Step Instructions

### 1. Start the Infrastructure (Kafka and Zookeeper)
- Open a terminal in the project root directory (`c:/Users/91810/Desktop/Herd-Behavier`).
- Run the following command to start the services:
  ```
  docker-compose up -d
  ```
- This starts Zookeeper on port 2181 and Kafka on port 9092.
- Verify with: `docker-compose ps`

### 2. Set Up and Run the Backend (FastAPI)
- Navigate to the `backend` directory:
  ```
  cd backend
  ```
- Install Python dependencies:
  ```
  python.exe -m pip install --upgrade pip
  pip cache purge
  pip install --no-cache-dir -r requirements.txt
  ```
- Run the FastAPI server from the project root:
  ```
  python -m uvicorn backend.tracker_server:app --host 0.0.0.0 --port 8000 --reload
  ```
- The backend will start on `http://localhost:8000`.
- It connects to Kafka and provides endpoints like `/track_event` and WebSocket at `/ws/alerts`.

### 3. Set Up and Run the Frontend (React)
- Open a new terminal and navigate to the `frontend` directory:
  ```
  cd frontend
  ```
- Install Node.js dependencies:
  ```
  npm install
  ```
- Start the React development server:
  ```
  npm start
  ```
- The frontend will open in your browser at `http://localhost:3000`.
- It will reload automatically on changes.

## Additional Notes
- Ensure Kafka is running before starting the backend.
- The backend uses WebSockets for real-time alerts; connect to `ws://localhost:8000/ws/alerts` from the frontend.
- To stop the services:
  - Frontend: Press `Ctrl+C` in the frontend terminal.
  - Backend: Press `Ctrl+C` in the backend terminal.
  - Docker services: Run `docker-compose down`.
- If you encounter issues, check console logs for errors.

## Troubleshooting
- **Pip Installation Errors**: Use `--no-cache-dir` and ensure Python version compatibility.
- **Module Not Found**: Ensure `__init__.py` is in the `backend` directory and run from the project root.
- **Uvicorn Not Recognized**: Use `python -m uvicorn` instead of `uvicorn`.
