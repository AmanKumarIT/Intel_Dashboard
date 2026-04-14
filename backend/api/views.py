from rest_framework.decorators import api_view
from rest_framework.response import Response
import json
import time
from .db import get_collection, get_cache

def get_cached_response(cache_key, fetch_func, ttl=300):
    cache = get_cache()
    if cache:
        try:
            cached_data = cache.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
        except Exception as e:
            print(f"Redis get error: {e}")
            
    # Fetch from DB if no cache
    data = fetch_func()
    
    if cache and data:
        try:
            cache.setex(cache_key, ttl, json.dumps(data))
        except Exception as e:
            print(f"Redis set error: {e}")
            
    return data

@api_view(['GET'])
def overview(request):
    def fetch_overview():
        brands_col = get_collection("brands")
        default_empty = {"total_brands": 0, "total_products": 0, "total_reviews": 0, "avg_sentiment": 0, "avg_price": 0}
        
        if brands_col is None:
            return default_empty
        
        try:
            brands_data = list(brands_col.find({}, {'_id': False}))
            if not brands_data:
                return default_empty
                
            total_brands = len(brands_data)
            total_products = sum(b.get("total_products", 0) for b in brands_data)
            total_reviews = sum(b.get("total_reviews", 0) for b in brands_data)
            avg_sentiment = sum(b.get("avg_sentiment", 0) for b in brands_data) / total_brands
            avg_price = sum(b.get("avg_price", 0) for b in brands_data) / total_brands
            
            return {
                "total_brands": total_brands,
                "total_products": total_products,
                "total_reviews": total_reviews,
                "avg_sentiment": round(avg_sentiment, 2),
                "avg_price": round(avg_price, 2)
            }
        except Exception as e:
            print(f"Error fetching overview: {e}")
            return default_empty
        
    data = get_cached_response("dashboard_overview", fetch_overview, ttl=60) # Short TTL for live feel
    return Response(data if data else {"total_brands": 0, "total_products": 0, "total_reviews": 0, "avg_sentiment": 0, "avg_price": 0})

@api_view(['GET'])
def brands(request):
    def fetch_brands():
        brands_col = get_collection("brands")
        if brands_col is None:
            return []
        
        try:
            data = list(brands_col.find({}, {'_id': False}))
            for d in data:
                d["avg_price"] = round(d.get("avg_price", 0), 2)
                d["avg_discount"] = round(d.get("avg_discount", 0), 2)
                d["avg_rating"] = round(d.get("avg_rating", 0), 2)
                d["avg_sentiment"] = round(d.get("avg_sentiment", 0), 2)
            return data
        except Exception as e:
            print(f"Error fetching brands: {e}")
            return []
        
    data = get_cached_response("brands_overview", fetch_brands, ttl=60)
    return Response(data if data is not None else [])

@api_view(['GET'])
def brand_detail(request, name):
    def fetch_brand():
        brands_col = get_collection("brands")
        products_col = get_collection("products")
        if brands_col is None or products_col is None:
            return None
            
        brand = brands_col.find_one({"brand": {"$regex": f"^{name}$", "$options": "i"}}, {'_id': False})
        if brand:
            # Also fetch products associated to the brand
            products = list(products_col.find({"brand": brand["brand"]}, {'_id': False}))
            brand["products"] = products
            return brand
        return None
        
    data = get_cached_response(f"brand_detail_{name}", fetch_brand, ttl=300)
    if not data:
        return Response({"error": "Brand not found"}, status=404)
    return Response(data)

@api_view(['GET'])
def product_detail(request, product_id):
    # Pagination
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 5))
    skip = (page - 1) * page_size

    def fetch_product():
        products_col = get_collection("products")
        reviews_col = get_collection("reviews")
        if products_col is None or reviews_col is None:
            return None
            
        product = products_col.find_one({"id": product_id}, {'_id': False})
        if product:

            # Stats (expensive, maybe precompute later if needed)
            total_reviews = reviews_col.count_documents({"product_id": product_id})
            
            # Themes Summary (Aggregated)
            pipeline = [
                {"$match": {"product_id": product_id}},
                {"$unwind": "$themes"},
                {"$group": {
                    "_id": "$themes",
                    "positive": {"$sum": {"$cond": [{"$eq": ["$sentiment_label", "positive"]}, 1, 0]}},
                    "negative": {"$sum": {"$cond": [{"$eq": ["$sentiment_label", "negative"]}, 1, 0]}},
                    "neutral": {"$sum": {"$cond": [{"$eq": ["$sentiment_label", "neutral"]}, 1, 0]}}
                }}
            ]
            themes_aggr = list(reviews_col.aggregate(pipeline))
            themes_summary = {t["_id"]: {"positive": t["positive"], "negative": t["negative"], "neutral": t["neutral"]} for t in themes_aggr}
            
            # Paginated reviews
            product_reviews = list(reviews_col.find({"product_id": product_id}, {'_id': False}).skip(skip).limit(page_size))
            
            product["themes_summary"] = themes_summary
            product["reviews_sample"] = product_reviews
            product["total_reviews"] = total_reviews
            product["current_page"] = page
            return product
        return None
        
    # Use dynamic cache key for pagination
    cache_key = f"product_detail_{product_id}_p{page}_s{page_size}"
    data = get_cached_response(cache_key, fetch_product, ttl=300)
    
    if not data:
         return Response({"error": "Product not found"}, status=404)
    return Response(data)

@api_view(['GET'])
def agent_insights(request):
    def fetch_insights():
        insights_col = get_collection("insights")
        if insights_col is None:
            return []
            
        return list(insights_col.find({}, {'_id': False}))
        
    data = get_cached_response("agent_insights", fetch_insights, ttl=60)
    if not data:
        data = []
    return Response(data)

@api_view(['GET'])
def system_status(request):
    """Returns the health and last update time of the data pipeline."""
    brands_col = get_collection("brands")
    if brands_col is None:
        return Response({"status": "unavailable"}, status=503)
        
    latest_brand = brands_col.find_one({}, sort=[("updated_at", -1)])
    last_update = latest_brand.get("updated_at") if latest_brand else 0
    
    return Response({
        "status": "online",
        "last_pipeline_update": last_update,
        "is_simulated": last_update == 0,
        "server_time": time.time()
    })

