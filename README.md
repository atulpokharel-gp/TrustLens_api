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