import os
import sys
import json
import time
import pika

# Add backend API to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from api.db import get_collection, get_queue_connection

def compute_analytics():
    products_col = get_collection("products")
    reviews_col = get_collection("reviews")
    brands_col = get_collection("brands")
    
    if products_col is None or reviews_col is None or brands_col is None:
        print("MongoDB not connected. Cannot compute analytics.")
        return
        
    print("Computing metrics across brands...")
    
    # Get all unique brands from products
    products = list(products_col.find({}))
    brands_set = set(p.get("brand") for p in products if p.get("brand"))
    
    for brand in brands_set:
        brand_prods = [p for p in products if p.get("brand") == brand]
        brand_reviews = list(reviews_col.find({"brand": brand}))
        
        avg_price = sum(p.get("price", 0) for p in brand_prods) / len(brand_prods) if brand_prods else 0
        avg_discount = sum(p.get("discount_percent", 0) for p in brand_prods) / len(brand_prods) if brand_prods else 0
        avg_rating = sum(p.get("rating", 0) for p in brand_prods) / len(brand_prods) if brand_prods else 0
        
        avg_sentiment = sum(r.get("sentiment_score", 0) for r in brand_reviews) / len(brand_reviews) if brand_reviews else 0
        
        brand_doc = {
            "brand": brand,
            "avg_price": avg_price,
            "avg_discount": avg_discount,
            "avg_rating": avg_rating,
            "avg_sentiment": avg_sentiment,
            "total_products": len(brand_prods),
            "total_reviews": len(brand_reviews),
            "updated_at": time.time()
        }
        
        brands_col.update_one(
            {"brand": brand},
            {"$set": brand_doc},
            upsert=True
        )
        print(f"Updated analytics for {brand}")

def on_trigger(ch, method, properties, body):
    try:
        msg = json.loads(body)
        print(f"Received analytics trigger: {msg.get('action')}")
        compute_analytics()
        
        # Optionally trigger insights update after analytics
        ch.basic_publish(
            exchange='',
            routing_key='insights_trigger',
            body=json.dumps({"action": "refresh_insights", "timestamp": time.time()})
        )
    except Exception as e:
        print(f"Error in analytics trigger: {e}")
    finally:
        ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    print("--- Analytics Worker Starting ---")
    connection = get_queue_connection()
    if not connection:
        # Fallback to single run if queue is unavailable during setup
        print("Queue connection failed. Running as one-off script.")
        compute_analytics()
        return

    channel = connection.channel()
    channel.queue_declare(queue='analytics_trigger', durable=True)
    channel.queue_declare(queue='insights_trigger', durable=True)
    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(queue='analytics_trigger', on_message_callback=on_trigger)

    print(' [*] Waiting for analytics_trigger messages...')
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--once':
        compute_analytics()
    else:
        main()

