import pika
import json
import os
import sys
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Add backend API to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from api.db import get_queue_connection

analyzer = SentimentIntensityAnalyzer()

# Global channel for output to avoid reconnecting
output_channel = None

def process_sentiment(ch, method, properties, body):
    global output_channel
    try:
        review_data = json.loads(body)
        text = review_data.get("text", "")
        
        # Sentiment Analysis
        scores = analyzer.polarity_scores(text)
        compound = scores["compound"]
        
        if compound >= 0.05:
            sentiment_class = "positive"
        elif compound <= -0.05:
            sentiment_class = "negative"
        else:
            sentiment_class = "neutral"
            
        review_data["sentiment_score"] = compound
        review_data["sentiment_label"] = sentiment_class
        
        # Verify output channel
        if output_channel is None or output_channel.is_closed:
            print("Output channel closed. Reconnecting...")
            conn = get_queue_connection()
            if conn:
                output_channel = conn.channel()
                output_channel.queue_declare(queue='reviews_theme_queue', durable=True)
            else:
                raise Exception("Could not establish output connection")

        output_channel.basic_publish(
            exchange='',
            routing_key='reviews_theme_queue',
            body=json.dumps(review_data),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        print(f"Processed sentiment for review {review_data.get('product_id')[:8]}...")
    except Exception as e:
        print(f"Error processing sentiment: {e}")
    finally:
        ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    global output_channel
    print("--- Review Sentiment Worker Starting ---")
    
    connection = get_queue_connection()
    if not connection:
        print("CRITICAL: Could not connect to RabbitMQ.")
        return

    # Input channel
    channel = connection.channel()
    channel.queue_declare(queue='reviews_raw', durable=True)
    channel.basic_qos(prefetch_count=10) # Process in small batches

    # Setup output channel separately if needed, or use same connection
    output_channel = connection.channel()
    output_channel.queue_declare(queue='reviews_theme_queue', durable=True)

    channel.basic_consume(queue='reviews_raw', on_message_callback=process_sentiment)

    print(' [*] Waiting for reviews_raw messages. To exit press CTRL+C')
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == '__main__':
    main()

