# app/main.py
from fastapi import FastAPI
from contextlib import asynccontextmanager
import logging
from app import config
from app.database import init_db
from app.api.v1.routes import api_router

# Setup logging (consider moving detailed setup to a separate config file)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Lifespan manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup events
    init_db() # Initialize database
    # Add other startup logic if needed
    logger.info("Application startup complete.")
    yield
    # Shutdown events (if any)
    logger.info("Application shutdown.")

# Create FastAPI app instance
app = FastAPI(
    title="Universal Review Parser & Summarizer API",
    lifespan=lifespan # Attach lifespan manager
)

# Include the main API router
app.include_router(api_router, prefix="/api/v1") # Prefix for all v1 endpoints

# Root endpoint (optional)
@app.get("/")
async def root():
    return {"message": "Welcome to the Universal Review Parser & Summarizer API"}

