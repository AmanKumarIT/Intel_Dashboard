import json
import os
import sys

# Ensure backend is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))

from backend.api.db import get_queue_connection
from amazon_scraper import scrape_amazon, generate_mock_data

def publish_to_queue(data):
    connection = get_queue_connection()
    if not connection:
        print("CRITICAL: Could not connect to RabbitMQ. Aborting publish.")
        return
        
    try:
        channel = connection.channel()

        # Declare queues
        channel.queue_declare(queue='products_raw', durable=True)
        channel.queue_declare(queue='reviews_raw', durable=True)

        print(f"Publishing data for {len(data)} brands to RabbitMQ...")
        
        product_count = 0
        review_count = 0
        
        for brand_data in data:
            brand_name = brand_data["brand"]
            
            # Publish products
            for product in brand_data.get("products", []):
                product["brand"] = brand_name
                channel.basic_publish(
                    exchange='',
                    routing_key='products_raw',
                    body=json.dumps(product),
                    properties=pika.BasicProperties(delivery_mode=2) # Persistent
                )
                product_count += 1
                
            # Publish reviews
            for review in brand_data.get("reviews", []):
                review["brand"] = brand_name
                channel.basic_publish(
                    exchange='',
                    routing_key='reviews_raw',
                    body=json.dumps(review),
                    properties=pika.BasicProperties(delivery_mode=2) # Persistent
                )
                review_count += 1

        print(f"Successfully pushed {product_count} products and {review_count} reviews to queue.")
    except Exception as e:
        print(f"Error during publishing: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    print("--- Starting Scraper Pipeline ---")
    # Scrape only a few pages for testing if needed, or full run
    try:
        data = scrape_amazon()
        if not data:
            print("Scraper returned no data. Falling back to mock data.")
            data = generate_mock_data()
    except Exception as e:
        print(f"Scraper failed with error: {e}")
        print("Falling back to simulated data...")
        data = generate_mock_data()
        
    publish_to_queue(data)
    print("--- Pipeline Triggered Successfully ---")
