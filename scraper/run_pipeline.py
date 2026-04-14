import os
import sys
from amazon_scraper import generate_mock_data, OUTPUT_FILE as RAW_FILE
from data_processor import process_data
import json

def run():
    print("Force generating mock data due to missing playwright binary...")
    dataset = generate_mock_data()
    
    os.makedirs(os.path.dirname(RAW_FILE), exist_ok=True)
    with open(RAW_FILE, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=4)
        
    print(f"Data saved to {RAW_FILE}")
    print("Running processor...")
    process_data()

if __name__ == "__main__":
    run()
