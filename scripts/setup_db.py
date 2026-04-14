import os
import sys
from pymongo import ASCENDING, DESCENDING

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from api.db import get_collection

def setup_indexes():
    print("Setting up MongoDB indexes...")
    
    # Products indexes
    products = get_collection("products")
    if products is not None:
        products.create_index([("id", ASCENDING)], unique=True)
        products.create_index([("brand", ASCENDING)])
        products.create_index([("price", ASCENDING)])
        print("Indexes created for 'products' collection.")
        
    # Reviews indexes
    reviews = get_collection("reviews")
    if reviews is not None:
        reviews.create_index([("product_id", ASCENDING)])
        reviews.create_index([("brand", ASCENDING)])
        reviews.create_index([("sentiment_score", DESCENDING)])
        reviews.create_index([("sentiment_label", ASCENDING)])
        print("Indexes created for 'reviews' collection.")
        
    # Brands indexes
    brands = get_collection("brands")
    if brands is not None:
        brands.create_index([("brand", ASCENDING)], unique=True)
        print("Indexes created for 'brands' collection.")

if __name__ == "__main__":
    setup_indexes()
