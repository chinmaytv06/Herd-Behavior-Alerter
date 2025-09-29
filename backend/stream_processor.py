import faust
from typing import Optional
import statistics
import os
from alerting import send_email, send_slack_message

app = faust.App('herd-behavior-processor', broker='kafka://localhost:9092', value_serializer='json')

class UserEvent(faust.Record, serializer='json'):
    event_type: str
    product_id: str
    user_id: Optional[str]
    timestamp: Optional[int]

user_events_topic = app.topic('user-events', value_type=UserEvent)
alerts_topic = app.topic('alerts', value_type=dict)

# Table to keep current count per product in the current window
product_current_count = app.Table('product_current_count', default=int)

# Table to keep historical counts per product
product_history = app.Table('product_history', default=list)

WINDOW_SIZE = int(os.getenv('WINDOW_SIZE', 10))  # Configurable
STD_MULTIPLIER = float(os.getenv('STD_MULTIPLIER', 1.5))  # Refined threshold

@app.agent(user_events_topic)
async def process_user_events(events):
    async for event in events:
        product_current_count[event.product_id] += 1

@app.timer(60.0, on_leader=True)
async def check_anomalies():
    for product_id in list(product_current_count.keys()):
        current_count = product_current_count[product_id]
        history = product_history[product_id]
        history.append(current_count)
        if len(history) > WINDOW_SIZE:
            history.pop(0)
        product_history[product_id] = history

        if len(history) >= WINDOW_SIZE:
            mean = statistics.mean(history)
            stdev = statistics.stdev(history) if len(history) > 1 else 0
            if current_count > mean + STD_MULTIPLIER * stdev:
                alert = {
                    'product_id': product_id,
                    'count': current_count,
                    'mean': mean,
                    'stdev': stdev,
                    'message': f'Anomaly detected for product {product_id}: activity {current_count} is above baseline'
                }
                await alerts_topic.send(value=alert)
                # Send external alerts
                send_email(f"Anomaly Alert: {product_id}", alert['message'])
                send_slack_message(alert['message'])

        # Reset current count for next window
        product_current_count[product_id] = 0

if __name__ == '__main__':
    app.main()
