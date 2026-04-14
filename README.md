# Luggage Competitive Intelligence Dashboard (v2.0)

A production-grade, scalable data intelligence platform that monitors Amazon India luggage brands in near real-time. This system uses a decoupled micro-service architecture with a streaming data pipeline, asynchronous processing workers, and a live-updating React dashboard.

## 🚀 Key Features

- **Decoupled Data Ingestion**: Playwright-based scraper running as an independent service.
- **Micro-Worker Pipeline**: Chained workers (Sentiment -> Themes -> Analytics -> Insights) for horizontal scalability.
- **Streaming Architecture**: RabbitMQ-based message broker for reliable data flow.
- **Near Real-Time UI**: React frontend with automated polling, live status indicators, and precomputed fast APIs.
- **Production Persistence**: MongoDB for structured data and Redis for high-performance caching.

---

## 🏗️ Technical Architecture

```mermaid
graph TD
    A[Amazon Scraper] -->|Raw Data| B(RabbitMQ: products_raw/reviews_raw)
    B --> C[Sentiment Worker]
    C -->|Enriched| D(RabbitMQ: themes_queue)
    D --> E[Theme Worker]
    E -->|Structured| F[(MongoDB)]
    
    F --> G[Analytics Worker]
    G -->|Aggregated| H(MongoDB: brands)
    H --> I[Insights Generator]
    I -->|Intelligence| J(MongoDB: insights)
    
    J --> K[Django REST API]
    K <--> L[(Redis Cache)]
    K --> M[React Dashboard]
    M -->|Status Check| K
```

---

## 🛠️ Installation & Setup

### 1. Prerequisites
- **Python 3.10+**
- **Node.js 18+**
- **RabbitMQ** (Running on `localhost:5672`)
- **Redis** (Running on `localhost:6379`)
- **MongoDB** (Atlas Cluster or local)

### 2. Environment Configuration
Create a `.env` file in the root directory:
```bash
MONGO_URI=your_mongodb_connection_string
REDIS_HOST=localhost
REDIS_PORT=6379
RABBITMQ_HOST=localhost
```

### 3. Backend & Worker Setup
```bash
# Setup Virtual Environment
python -m venv venv
.\venv\Scripts\activate

# Install Dependencies
pip install -r requirements.txt
playwright install chromium

# Initialize Database Indexes
python scripts/setup_db.py
```

---

## 🚦 Running the System

To run the full stack, you must start the Message Broker (RabbitMQ), the Workers, the API, and the Frontend.

### Step 1: Start Processing Workers
Open separate terminal tabs for each worker (or use a process manager like PM2):
```bash
python workers/product_worker.py
python workers/review_sentiment_worker.py
python workers/review_theme_worker.py
python workers/analytics_worker.py
python workers/insights_worker.py
```

### Step 2: Start Django API Backend
```bash
cd backend
..\venv\Scripts\python manage.py runserver 8000
```

### Step 3: Start React Frontend
```bash
cd frontend
npm install
npm run dev
```

### Step 4: Trigger the Pipeline
You can manually trigger a full scrape and analytics refresh:
```bash
python scripts/run_pipeline.py
```

---

## ⏰ Automation (Scheduling)

The system is designed to run automatically every 6-12 hours.
- **Windows**: Use `scripts/automation_guide.md` to set up Windows Task Scheduler.
- **Linux**: Configure `cron` jobs as follows:
  ```bash
  0 */6 * * * /path/to/venv/python /path/to/scripts/run_pipeline.py
  ```

---

## 📊 Methodology & Insights
- **Sentiment Analysis**: Uses NLP (VADER) to score review text from -1.0 to 1.0.
- **Theme Extraction**: Rule-based categorization of recurring complaints (Wheels, Handles, Durability).
- **Agent Insights**: An intelligent logic engine that identifies anomalies, such as brands with high ratings but failing physical components.

---

## 🛠️ Maintenance & Monitoring
- Check the **Pipeline Status** indicator in the Dashboard sidebar.
- Logs for pipeline stages are printed in the respective worker terminals.
- Use `scripts/setup_db.py` to rebuild indexes if database collections are wiped.
