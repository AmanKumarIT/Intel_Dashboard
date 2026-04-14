import pika
import json
import os
import sys

# Add backend API to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from api.db import get_collection, get_queue_connection

def process_product(ch, method, properties, body):
    try:
        product_data = json.loads(body)
        collection = get_collection("products")
        if collection is not None:
            # Upsert product based on ID
            collection.update_one(
                {"id": product_data["id"]},
                {"$set": product_data},
                upsert=True
            )
            print(f"Upserted product: {product_data['id']}")
        else:
            print("MongoDB not connected. Skipping DB write.")
    except Exception as e:
        print(f"Error processing product: {e}")
    finally:
        ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    print("--- Product Worker Starting ---")
    connection = get_queue_connection()
    if not connection:
        print("CRITICAL: Could not connect to RabbitMQ.")
        return

    channel = connection.channel()
    channel.queue_declare(queue='products_raw', durable=True)
    channel.basic_qos(prefetch_count=10)

    channel.basic_consume(queue='products_raw', on_message_callback=process_product)

    print(' [*] Waiting for products_raw messages. To exit press CTRL+C')
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == '__main__':
    main()

