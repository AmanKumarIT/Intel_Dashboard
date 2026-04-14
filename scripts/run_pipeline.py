import os
import sys
import json
import time
import pika

# Add root and backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))

from backend.api.db import get_queue_connection

def trigger_pipeline():
    print("--- Pipeline Controller: Starting Data Refresh ---")
    
    # 1. Ensure RabbitMQ is up
    connection = get_queue_connection()
    if not connection:
        print("CRITICAL: Message Queue unavailable.")
        return

    try:
        channel = connection.channel()
        
        # 2. Trigger Scraper
        # In a real system, we'd run the producer.py script
        print("Step 1: Triggering Scraper/Producer...")
        # Since we are in python, let's just run it
        import subprocess
        subprocess.run([sys.executable, "scraper/producer.py"], check=True)
        
        # 3. Trigger Analytics (This happens after processing, ideally we'd wait for workers)
        # For simplicity in this demo script, we'll trigger it after a short delay or assume workers are fast
        print("Step 2: Sending Analytics Trigger...")
        channel.queue_declare(queue='analytics_trigger', durable=True)
        channel.basic_publish(
            exchange='',
            routing_key='analytics_trigger',
            body=json.dumps({"action": "refresh_analytics", "timestamp": time.time()}),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        
        print("--- Pipeline Triggered Successfully ---")
        print("Data will flow through: Scraper -> Sentiment -> Theme -> DB -> Analytics -> Insights")
        
    except Exception as e:
        print(f"Error triggering pipeline: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    trigger_pipeline()
