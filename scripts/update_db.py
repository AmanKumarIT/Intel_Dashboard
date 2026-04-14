import os
import sys

# Trigger analytics and insights manually
try:
    print("Running analytics sync...")
    os.system("python ../workers/analytics_worker.py")
    
    print("Running insights generator...")
    os.system("python ../workers/insights_worker.py")
    
    print("DB updating sync completed successfully.")
except Exception as e:
    print(f"Error running db sync: {e}")
