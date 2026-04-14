import os
import redis
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv

root_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
env_path = os.path.join(root_dir, '.env')
if os.path.exists(env_path):
    load_dotenv(env_path, override=True)
else:
    load_dotenv(os.path.join(root_dir, '.env.example'), override=True)

MONGO_URI = os.getenv("MONGO_URI", "")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")

_client = None
_redis_client = None

def get_db():
    global _client
    if not MONGO_URI:
        print("WARNING: MONGO_URI not found in environment variables. Connect fallback needed.")
        return None
        
    if _client is None:
        try:
            _client = MongoClient(MONGO_URI, server_api=ServerApi('1'))
        except Exception as e:
            print("ERROR connecting to MongoDB:", e)
            return None
            
    return _client.intel_dashboard

def get_collection(collection_name):
    db = get_db()
    if db is not None:
        return db[collection_name]
    return None

def get_cache():
    global _redis_client
    if _redis_client is None:
        try:
            _redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
        except Exception as e:
            print("ERROR connecting to Redis:", e)
            return None
    return _redis_client

def get_queue_connection():
    import pika
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST, heartbeat=600, blocked_connection_timeout=300))
        return connection
    except Exception as e:
        print(f"ERROR connecting to RabbitMQ: {e}")
        return None

