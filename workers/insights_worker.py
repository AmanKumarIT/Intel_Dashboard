import os
import sys
import json
import time
import pika

# Add backend API to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from api.db import get_collection, get_queue_connection

def generate_insights():
    brands_col = get_collection("brands")
    insights_col = get_collection("insights")
    
    if brands_col is None or insights_col is None:
        print("MongoDB not connected. Cannot generate insights.")
        return
        
    print("Generating AI Agent insights...")
    data = list(brands_col.find({}))
    if not data:
        return
        
    insights = []
    
    # Sort for various metrics
    by_sentiment = sorted(data, key=lambda x: x.get("avg_sentiment", 0), reverse=True)
    by_price = sorted(data, key=lambda x: x.get("avg_price", 0), reverse=True)
    by_discount = sorted(data, key=lambda x: x.get("avg_discount", 0), reverse=True)
    by_rating = sorted(data, key=lambda x: x.get("avg_rating", 0), reverse=True)
    
    # 1. Best Value for Money
    max_price = by_price[0]["avg_price"]
    value_scores = []
    for b in data:
        # High sentiment + Low price = High value
        v_score = b.get("avg_sentiment", 0) * (max_price - b.get("avg_price", 0) + 1)
        value_scores.append((b["brand"], v_score))
    best_value = sorted(value_scores, key=lambda x: x[1], reverse=True)[0]
    
    insights.append({
        "type": "positive",
        "title": "Best Value for Money",
        "description": f"**{best_value[0]}** offers the best value. It maintains a high customer sentiment relative to its more affordable pricing."
    })
    
    # 2. Premium but Poor Sentiment
    premium_brand = by_price[0]
    if premium_brand["brand"] != by_sentiment[0]["brand"] and len(by_sentiment) > 1:
        if premium_brand["brand"] == by_sentiment[-1]["brand"]:
             insights.append({
                "type": "negative",
                "title": "Premium Price, Weak Sentiment",
                "description": f"**{premium_brand['brand']}** is positioned as a premium brand with the highest average price, but ranks lowest in customer sentiment."
            })
            
    # 3. High Rating vs Low Sentiment Anomaly
    for b in data:
        rank_rating = [x["brand"] for x in by_rating].index(b["brand"])
        rank_sentiment = [x["brand"] for x in by_sentiment].index(b["brand"])
        if rank_rating == 0 and rank_sentiment >= len(data) - 1:
            insights.append({
                "type": "warning",
                "title": "Rating Anomaly Detected",
                "description": f"**{b['brand']}** has the highest average star rating but lowest NLP sentiment. Check for review bias."
            })
            
    # 4. Dependency on Discounts
    highest_discount = by_discount[0]
    if highest_discount.get("avg_discount", 0) > 40:
        insights.append({
            "type": "neutral",
            "title": "Discount Reliance",
            "description": f"**{highest_discount['brand']}** relies heavily on aggressive discounting strategies (avg {highest_discount['avg_discount']}% off)."
        })
        
    # Clear old insights and insert new
    insights_col.delete_many({})
    if insights:
        insights_col.insert_many(insights)
    
    print(f"Generated {len(insights)} insights.")

def on_trigger(ch, method, properties, body):
    try:
        msg = json.loads(body)
        print(f"Received insights trigger: {msg.get('action')}")
        generate_insights()
    except Exception as e:
        print(f"Error in insights trigger: {e}")
    finally:
        ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    print("--- Insights Worker Starting ---")
    connection = get_queue_connection()
    if not connection:
        print("Queue connection failed. Running as one-off script.")
        generate_insights()
        return

    channel = connection.channel()
    channel.queue_declare(queue='insights_trigger', durable=True)
    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(queue='insights_trigger', on_message_callback=on_trigger)

    print(' [*] Waiting for insights_trigger messages...')
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--once':
        generate_insights()
    else:
        main()

