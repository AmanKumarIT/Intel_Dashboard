import pika
import json
import os
import sys
import hashlib

# Add backend API to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from api.db import get_collection, get_queue_connection

THEMES = ["wheels", "handle", "zipper", "durability", "size", "space"]

def detect_themes(text):
    text_lower = text.lower()
    detected = []
    for theme in THEMES:
        if theme in text_lower:
            detected.append(theme)
    if "zip" in text_lower and "zipper" not in detected:
        detected.append("zipper")
    if "sturdy" in text_lower or "break" in text_lower:
        if "durability" not in detected:
            detected.append("durability")
    return detected

def process_themes(ch, method, properties, body):
    try:
        review_data = json.loads(body)
        text = review_data.get("text", "")
        
        # Theme Detection
        review_data["themes"] = detect_themes(text)
        
        # We need a unique ID for upsert
        review_id = hashlib.md5(f"{review_data.get('product_id')}_{text}".encode()).hexdigest()
        review_data["_id"] = review_id
        
        collection = get_collection("reviews")
        if collection is not None:
            # Upsert
            collection.update_one(
                {"_id": review_id},
                {"$set": review_data},
                upsert=True
            )
            print(f"Upserted processed review: {review_id[:8]}...")
        else:
            print("MongoDB not connected. Skipping DB write.")
            
    except Exception as e:
        print(f"Error processing themes: {e}")
    finally:
        ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    print("--- Review Theme Worker Starting ---")
    connection = get_queue_connection()
    if not connection:
        print("CRITICAL: Could not connect to RabbitMQ.")
        return

    channel = connection.channel()
    channel.queue_declare(queue='reviews_theme_queue', durable=True)
    channel.basic_qos(prefetch_count=10)

    channel.basic_consume(queue='reviews_theme_queue', on_message_callback=process_themes)

    print(' [*] Waiting for reviews_theme_queue messages. To exit press CTRL+C')
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == '__main__':
    main()

