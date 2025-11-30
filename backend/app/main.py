import logging
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.routers import emails, health, prompts, drafts, agent
from app.db import SupabaseClient
from app.middleware import (
    exception_handler,
    http_exception_handler,
    validation_exception_handler
)

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    logger.info("Starting Email Productivity Agent API...")
    try:
        # Initialize database
        await SupabaseClient.initialize_database()
        logger.info("Database initialization completed")
    except Exception as e:
        logger.warning(f"Database initialization skipped: {str(e)}")
        logger.info("Application will continue with limited functionality")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Email Productivity Agent API...")

app = FastAPI(
    title="Email Productivity Agent",
    description="AI-powered email productivity assistant",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Error handling middleware
app.add_exception_handler(Exception, exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(emails.router, prefix="/api", tags=["emails"])
app.include_router(prompts.router, prefix="/api", tags=["prompts"])
app.include_router(drafts.router, prefix="/api", tags=["drafts"])
app.include_router(agent.router, prefix="/api", tags=["agent"])

@app.get("/")
async def root():
    return {"message": "Email Productivity Agent API", "version": "1.0.0"}

