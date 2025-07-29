# Trust Lens: Universal Review Parser & Analyzer

**Author:** Atul Pokharel && Ruman Dangol

**Automate the analysis of product reviews. Trust Lens parses e-commerce product pages (HTML/text) to extract structured data, identify pros/cons, calculate trust scores, and generate concise summaries.**

---

## 🌟 Project Overview

Trust Lens is a powerful API designed to transform unstructured product review data from various e-commerce platforms (like Amazon, AliExpress, Temu) into actionable insights. It combines custom parsing logic with advanced AI (Large Language Models) to provide a standardized, intelligent summary of product information and user sentiment.

The core idea is to act as a "lens" that focuses on the trustworthiness and value of a product based on its online reviews and details.

---

## ✨ Key Features

*   **Multi-Source Parsing:** Supports Amazon, AliExpress, Temu, and generic review pages.
*   **Hybrid Parsing Engine:**
    *   **Custom Parsers (BS4):** Efficiently extract structured data (product name, price, key specs, top reviews) from known sites.
    *   **LLM Power (Gemini/HF):** Handles complex analysis, extracts pros/cons, generates trust scores, and summarizes unstructured content.
*   **Fallback & Resilience:**
    *   **Rotating API Keys:** Manages multiple fallback Google Gemini API keys to automatically handle rate limits and improve uptime.
    *   **Hugging Face Fallback:** Uses Hugging Face Inference API as a backup when primary LLMs fail.
*   **Intelligent Summarization:** Produces structured summaries including product details, aggregated pros/cons, a calculated `trust_score`, and a `worth_buying` recommendation.
*   **Caching Layer:** Stores parsed results based on a content hash to dramatically improve speed and reduce redundant LLM/API calls for identical inputs.
*   **Robust HTML Handling:** Includes sophisticated HTML cleaning and preprocessing to deal with complex page structures.
*   **Monitoring & Logging:** Built-in API endpoints for health checks and accessing recent application logs.

---

## 🚀 Getting Started

### Prerequisites

*   Python 3.8+
*   `pip` (Python package installer)

### Installation

1.  **Clone the Repository:**
    ```bash
    git clone git remote add origin https://github.com/atulpokharel-gp/TrustLens_api.git
    ```
2.  **Create a Virtual Environment (Recommended):**
    ```bash
    python -m venv venv
    # On Windows use `venv\Scripts\activate`
    source venv/bin/activate
    ```
3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### Configuration (Environment Variables)

For security and flexibility, configure API keys and other settings using environment variables.

Create a `.env` file in the project root (or export them in your shell):

```bash
# .env
# --- Google Qwen API Keys (Primary & Fallbacks) ---
export GEMINI_API_KEY_1=your_actual_gemini_api_key_1_here
export GEMINI_API_KEY_2=your_actual_gemini_api_key_2_here
export GEMINI_API_KEY_3=your_actual_gemini_api_key_3_here
export GEMINI_API_KEY_4=your_actual_gemini_api_key_4_here

# --- Hugging Face API Token (Fallback) ---
export HF_TOKEN=your_actual_huggingface_token_here

# --- Optional: Customize Hugging Face Endpoint ---
# export HF_API_URL=https://api-inference.huggingface.co/models/your-preferred-model

```

## 🛠️ API Endpoints

*   **`POST /api/v1/parse-and-summarize/`**
    *   **Description:** Upload an HTML or text file containing product review data. The API processes the content and returns a structured `ProductSummary`.
    *   **Request:** `multipart/form-data` with a file part named `file`.
    *   **Response:** `200 OK` with a `ProductSummary` JSON object.
    *   **Logic:** Checks cache first. If not found, parses (custom/LLM), finalizes, caches, and returns the summary.

*   **`GET /api/v1/summaries/`**
    *   **Description:** Retrieve a paginated list of previously parsed and stored `ProductSummary` objects.
    *   **Query Parameters:**
        *   `limit` (int, default 10): Number of summaries per page (1-100).
        *   `offset` (int, default 0): Number of summaries to skip.
    *   **Response:** `200 OK` with a JSON array of `ProductSummary` objects.

*   **`GET /api/v1/health`**
    *   **Description:** Check the health and configuration status of the Trust Lens API.
    *   **Response:** `200 OK` with a `HealthMetrics` JSON object detailing service status, configured API keys, DB connection, and cache size estimate.

*   **`GET /api/v1/logs/`**
    *   **Description:** Access recent application logs for monitoring and debugging.
    *   **Query Parameters:**
        *   `limit` (int, default 50): Number of recent log entries to retrieve.
    *   **Response:** `200 OK` with a JSON array of `LogEntry` objects.


## 📁 Project Structure

The codebase is organized for clarity and maintainability:
```bash
TrustLens_api/
├── app/ # Main application package
│ ├── init.py
│ ├── main.py # FastAPI app instance, lifespan events
│ ├── config.py # Configuration settings (API keys, DB)
│ ├── database.py # Database interaction functions (SQLite)
│ ├── models/ # Pydantic models for data validation
│ │ ├── init.py
│ │ ├── domain.py # Core data models (ProductSummary, ReviewItem)
│ │ ├── api.py # API response models (HealthMetrics, LogEntry)
│ ├── core/ # Core application logic
│ │ ├── init.py
│ │ ├── html_cleaner.py # HTML cleaning and preprocessing
│ │ ├── site_detector.py # Logic to identify the e-commerce site
│ │ ├── parsers/ # Custom site-specific parsers
│ │ │ ├── init.py
│ │ │ ├── amazon.py
│ │ │ ├── aliexpress.py
│ │ │ └── temu.py
│ │ ├── llm_handler.py # LLM interaction, key rotation, fallback
│ │ ├── processor.py # Main orchestration logic
│ │ └── utils.py # General utility functions
│ ├── api/ # API layer
│ │ ├── init.py
│ │ └── v1/ # API version 1
│ │ ├── init.py
│ │ ├── routes.py # API router setup
│ │ └── endpoints/ # Individual endpoint handlers
│ │ ├── init.py
│ │ ├── parsing.py
│ │ ├── summaries.py
│ │ ├── health.py
│ │ └── logs.py
├── requirements.txt # Python dependencies
├── README.md # This file
└── run.py # Entry point script (optional)
```

## 🔮 Future Improvements & Ideas

Here are several avenues for enhancing Trust Lens:

1.  **Asynchronous Processing Queue:**
    *   Implement a task queue (e.g., using Celery with Redis/RabbitMQ, or a simple database-based queue) to handle long-running parsing/LLM tasks asynchronously. The `/parse-and-summarize/` endpoint would return a `task_id` immediately, and clients would poll a `/task-status/{task_id}` endpoint for the result.
2.  **Enhanced Authentication & Rate Limiting:**
    *   Add API key-based authentication for accessing protected endpoints (like `/logs/`).
    *   Implement more sophisticated rate limiting (e.g., per-API-key limits) using Redis or in-memory stores.
3.  **Persistent Caching Backend:**
    *   While SQLite provides basic caching, integrating Redis for the cache layer could offer better performance and scalability for high-frequency lookups.
4.  **Improved Custom Parsers:**
    *   Continuously refine and expand custom parsers for better accuracy and coverage of more e-commerce sites and page variations.
5.  **Advanced Data Analysis:**
    *   Perform sentiment analysis on individual reviews beyond just extracting text.
    *   Cluster reviews by topic or sentiment.
    *   Track price history if data is available.
6.  **Frontend Dashboard:**
    *   Develop a web interface to visualize summaries, compare products, and view logs/health metrics easily.
7.  **Database Abstraction:**
    *   Use an ORM like SQLAlchemy to make the database layer more flexible and allow easier switching between SQLite, PostgreSQL, etc.
8.  **Containerization:**
    *   Package the application using Docker for easier deployment and scaling.
9.  **Testing Suite:**
    *   Implement unit tests for parsers, LLM handlers, and core logic using `pytest`.


```bash

Explore the automatically generated interactive API documentation at:

http://localhost:8000/docs (Swagger UI)
http://localhost:8000/redoc (ReDoc)
http://54.172.225.244:8000/docs ( server UI )
```
