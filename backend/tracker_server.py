from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
from typing import List
import asyncio
import uvicorn
import json

app = FastAPI()

KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"
TOPIC = "user-events"
ALERTS_TOPIC = "alerts"

class UserEvent(BaseModel):
    event_type: str
    product_id: str
    user_id: str = None
    timestamp: int = None

producer = None
consumer = None

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.on_event("startup")
async def startup_event():
    global producer, consumer
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
    await producer.start()

    consumer = AIOKafkaConsumer(ALERTS_TOPIC, bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS, group_id="websocket-broadcaster")
    await consumer.start()
    asyncio.create_task(consume_alerts())

@app.on_event("shutdown")
async def shutdown_event():
    global producer, consumer
    if producer:
        await producer.stop()
    if consumer:
        await consumer.stop()

async def consume_alerts():
    async for message in consumer:
        alert = json.loads(message.value.decode('utf-8'))
        await manager.broadcast(json.dumps(alert))

@app.get("/")
async def root():
    return {"message": "Herd Behavior Tracker API is running"}

@app.post("/track_event")
async def track_event(event: UserEvent):
    event_data = event.dict()
    message = json.dumps(event_data).encode('utf-8')
    await producer.send_and_wait(TOPIC, message)
    return {"status": "event sent"}

@app.websocket("/ws/alerts")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Optionally handle incoming messages from client
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run("backend.tracker_server:app", host="0.0.0.0", port=8000, reload=True)
