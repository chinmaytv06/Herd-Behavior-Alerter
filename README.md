# Real-time E-commerce Herd Behavior Alerter

## Act 1 — The Problem (Why we need this)

Imagine you're running an online store during a festival season. Suddenly, thousands of people start clicking on one product — say, a limited-edition sneaker. But here's the problem: you only realize it the next morning in the sales report. By then, the trend has passed. You lost the golden chance to promote it, adjust pricing, or restock before it sold out.

This is where our project begins. We want to spot these sudden spikes instantly — detect when customers are swarming to a product in real time. That's what we call herd behavior.

## Act 2 — The Hero Arrives (Our Solution)

To solve this, we build a Real-time Herd Behavior Alerter. Think of it like a radar system:

• It watches every customer click or add-to-cart event as it happens.
• It compares current activity with the normal baseline.
• The moment it sees something unusual — a sudden rush — it raises a flag.
• Marketing teams get an alert instantly, and the dashboard lights up with the trending product.
So the team knows before it goes viral on social media.

## Act 3 — The Adventure (How we built it step by step)

### Week 1 — The Foundations

We started by setting up a backbone: Apache Kafka. This is like a high-speed railway for events. Then, we created a lightweight HTTP collector (FastAPI). Every time someone views or adds a product to cart, the tracker sends that information into Kafka. On the other side, we began sketching a React dashboard and a Streamlit dashboard, windows where trending products will soon appear.

### Week 2 — Giving Life to Data

Events are flowing into Kafka — but raw data is like noisy chatter. We needed a brain to make sense of it. So, we built a stream processor using Faust (Python). This processor listens to Kafka and starts counting activity per product, minute by minute. At the same time, we made the dashboards come alive using WebSockets — so the moment the backend detects something, the dashboards update instantly, no refresh needed.

### Midpoint — First Success

At this stage, the whole pipeline was alive: Browser → Kafka → Processor → Backend → Dashboards. We could see mock events showing up in real time. That was our first big win!

### Week 3 — The Secret Sauce: Detection Algorithm

Counting clicks isn't enough — we need to know when something is truly abnormal. So, we taught our processor to calculate a baseline average and standard deviation for each product. When current activity shoots far above the baseline — imagine 5 times higher than normal — it screams Alert! The dashboards instantly show the product in a 'Trending Now' list, with a small graph showing the spike.

### Week 4 — Polishing and Power-ups

We refined the thresholds, because too many false alerts would annoy the team. We tuned it carefully, like a musical instrument. We also connected the system to Slack and Email — so when a product trends, the team gets a message right away. Finally, we polished the dashboards with charts and trendlines, making it easy for marketing to see what's happening in the store this very second.

## Act 4 — The Victory (Final System)

In the end, we built a real-time radar for e-commerce trends:

• A high-throughput data pipeline using Kafka
• A smart processor that detects herd behavior
• Live dashboards powered by React and Streamlit
• Instant alerts via Slack and Email

Now, instead of waiting for tomorrow's reports, the business team knows in the moment what customers are excited about — and can act before the wave passes.

## Closing punchline (impact)

With this system, we turned customer behavior into a real-time advantage. What used to be invisible until it was too late… is now visible the instant it happens.

## High-Level Architecture

Users' browser events → lightweight HTTP collector (FastAPI) (produces to Kafka) → Kafka topic user_events → Stream processor (Faust) consumes user_events, computes per-product activity, detects anomalies and writes alerts to alerts topic → Backend (FastAPI) consumes alerts and (a) broadcasts to connected dashboards via WebSocket, (b) stores alerts/historical counts in DB, (c) sends Slack/email notifications → React and Streamlit dashboards connect via WebSocket and REST APIs to show "Trending Now", graphs and historical details.

## Event Schema

We use this consistently:

```json
{
  "event_id": "uuid-v4",
  "event_type": "view_product" | "add_to_cart" | "purchase",
  "user_id": "anon-or-hashed",
  "session_id": "string",
  "product_id": "string",
  "category": "string (optional)",
  "price": 199.99,
  "timestamp": "ISO8601 UTC",
  "metadata": { "page": "product", "referrer": "campaign-123" }
}
```

Key: use product_id as the Kafka message key so all events for a product go to the same partition (enables local aggregation).

## Project Structure

```
/herd-alerter
  /infra
    docker-compose.yml  # Kafka and Zookeeper setup
  /backend
    __init__.py
    alerting.py  # Slack and Email notifications
    requirements.txt
    stream_processor.py  # Faust processor for anomaly detection
    tracker_server.py  # FastAPI server for event collection and WebSocket
  /frontend
    /react  # (if separated, but currently in /frontend)
    package.json
    src/
      App.js
      ...
    streamlit_app.py  # Streamlit dashboard
    requirements.txt
  /tracker
    tracker.js  # JS tracker for browser events
  README.md
  RUN_INSTRUCTIONS.md
```

## Prerequisites

- **Docker and Docker Compose**: For running Kafka and Zookeeper.
- **Node.js and npm**: For the React frontend (version 14+ recommended).
- **Python 3.8+**: For the FastAPI backend, Streamlit, and Faust processor, along with pip.

## How to Run

### 1. Start the Infrastructure (Kafka and Zookeeper)

Open a terminal in the project root directory.

Run:
```
docker-compose up -d
```

This starts Zookeeper on port 2181 and Kafka on port 9092.

Verify with: `docker-compose ps`

### 2. Set Up and Run the Backend (FastAPI)

Navigate to the backend directory:
```
cd backend
```

Install Python dependencies:
```
pip install -r requirements.txt
```

Run the FastAPI server:
```
python -m uvicorn tracker_server:app --host 0.0.0.0 --port 8000 --reload
```

The backend will start on `http://localhost:8000`.

It connects to Kafka and provides endpoints like `/track_event` and WebSocket at `/ws/alerts`.

### 3. Run the Stream Processor (Faust)

In a new terminal (from project root or backend):
```
cd backend
faust -A stream_processor worker -l info
```

This starts the anomaly detection processor.

### 4. Set Up and Run the React Frontend

Open a new terminal and navigate to the frontend directory:
```
cd frontend
```

Install Node.js dependencies:
```
npm install
```

Start the React development server:
```
npm start
```

The frontend will open in your browser at `http://localhost:3000`.

### 5. Run the Streamlit Dashboard

In a new terminal:
```
cd frontend
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The Streamlit dashboard will open at `http://localhost:8501`.

## Additional Notes

- Ensure Kafka is running before starting the backend and processor.
- The backend uses WebSockets for real-time alerts; connect to `ws://localhost:8000/ws/alerts`.
- The Streamlit app is currently using mock data for simulation; in production, it would connect to the backend.
- To stop the services:
  - Frontend: Press `Ctrl+C` in the respective terminals.
  - Docker services: Run `docker-compose down`.

## Testing, Validation & Evaluation

- **Synthetic event generator**: Script that produces controlled spikes for certain product_ids to test detection latency and false positive behavior.
- **Metrics to track**:
  - Detection latency (time from first spike event to alert).
  - False positive rate (alerts that marketing marks as invalid).
  - Throughput (events/s) and system CPU/memory under load tests.
- **Acceptance tests**:
  - Pipeline handles X events/sec with <Y ms latency (define target).
  - Alerts accuracy on historical dataset — precision & recall.

## Scaling & Production Considerations

- **Partitioning**: Set Kafka partitions >= expected parallelism and key by product_id.
- **Idempotence**: Producer should enable idempotent writes if possible.
- **Exactly-once**: Careful — Faust has at-least-once guarantees; decide accordingly.
- **State size**: Use RocksDB for Faust tables and configure window expiry.
- **Backpressure**: Monitor consumer lag and auto-scale consumers.
- **Security**: TLS between services, authenticate APIs (API keys or JWT), sanitize incoming events, anonymize user IDs.
- **Data retention**: Keep raw events for short period, aggregated metrics longer.

## Quick Code & Commands Cheat-Sheet

• Start Kafka (local): `docker-compose up -d`
• Start Faust worker: `faust -A backend.stream_processor worker -l info`
• Start FastAPI: `uvicorn backend.tracker_server:app --host 0.0.0.0 --port 8000 --reload`
• Start React: `cd frontend && npm start`
• Start Streamlit: `cd frontend && streamlit run streamlit_app.py`

## Final Deliverables Checklist

• Docker Compose for dev cluster (Kafka + ZK)
• Collector code (FastAPI) + JS tracker snippet
• Stream processor (Faust code) that computes moving average/std and emits alerts
• FastAPI backend with WebSocket bridge + REST endpoints for history
• React dashboard showing Trending list + product detail chart
• Streamlit dashboard with mock data and simulation
• Alert integrations (Slack/email)
• Monitoring metrics + minimal Grafana dashboard (optional)
• Comprehensive README with setup and run instructions
