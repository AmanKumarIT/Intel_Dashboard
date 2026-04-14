import json
import os
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

RAW_FILE = "../data/raw_data.json"
PROCESSED_FILE = "../data/processed_data.json"

THEMES = ["wheels", "handle", "zipper", "durability", "size", "space"]

def detect_themes(text):
    text_lower = text.lower()
    detected = []
    for theme in THEMES:
        if theme in text_lower:
            detected.append(theme)
    # Adding synonyms logic
    if "zip" in text_lower and "zipper" not in detected:
        pass
    if "zip" in text_lower and "zipper" not in detected:
        detected.append("zipper")
    if "sturdy" in text_lower or "break" in text_lower:
        if "durability" not in detected:
            detected.append("durability")
    return detected

def process_data():
    print("Loading raw data...")
    if not os.path.exists(RAW_FILE):
        print("Raw data not found! Please run amazon_scraper.py first.")
        return
        
    with open(RAW_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    analyzer = SentimentIntensityAnalyzer()
    
    processed_brands = []
    
    for brand_entry in data:
        brand_name = brand_entry["brand"]
        print(f"Processing data for {brand_name}...")
        
        # Load products and reviews into DataFrames to simulate pandas processing
        products_df = pd.DataFrame(brand_entry["products"])
        reviews_df = pd.DataFrame(brand_entry["reviews"])
        
        # 1. Process Reviews: Sentiment & Themes
        review_sentiments = []
        review_themes = []
        
        for index, row in reviews_df.iterrows():
            text = row["text"]
            
            # Sentiment Analysis
            scores = analyzer.polarity_scores(text)
            compound = scores["compound"]
            
            if compound >= 0.05:
                sentiment_class = "positive"
            elif compound <= -0.05:
                sentiment_class = "negative"
            else:
                sentiment_class = "neutral"
                
            review_sentiments.append({
                "score": compound,
                "label": sentiment_class
            })
            
            # Theme Detection
            review_themes.append(detect_themes(text))
            
        reviews_df["sentiment_score"] = [s["score"] for s in review_sentiments]
        reviews_df["sentiment_label"] = [s["label"] for s in review_sentiments]
        reviews_df["themes"] = review_themes
        
        # Aggregate review data per product
        # Calculate average sentiment score per product
        prod_sentiments = reviews_df.groupby("product_id")["sentiment_score"].mean().reset_index()
        products_df = pd.merge(products_df, prod_sentiments, left_on="id", right_on="product_id", how="left")
        products_df["sentiment_score"] = products_df["sentiment_score"].fillna(0) # Default if no reviews
        
        # Combine processed data
        processed_brands.append({
            "brand": brand_name,
            "products": products_df.to_dict(orient="records"),
            "reviews": reviews_df.to_dict(orient="records"),
             # Top KPIs
            "avg_price": float(products_df["price"].mean()),
            "avg_discount": float(products_df["discount_percent"].mean()),
            "avg_rating": float(products_df["rating"].mean()),
            "avg_sentiment": float(reviews_df["sentiment_score"].mean()),
            "total_reviews": int(len(reviews_df)),
            "total_products": int(len(products_df))
        })
        
    with open(PROCESSED_FILE, "w", encoding="utf-8") as f:
        json.dump(processed_brands, f, indent=4)
        
    print(f"Processing complete. Saved to {PROCESSED_FILE}")

if __name__ == "__main__":
    process_data()
