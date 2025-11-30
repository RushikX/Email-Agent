from fastapi import APIRouter, Depends
from typing import Optional
from app.schemas import HealthResponse
from app.db import SupabaseClient, get_db
from app.llm import GeminiClient, get_llm
try:
    from supabase import Client
except ImportError:
    Client = None
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health_check(
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """Health check endpoint with database and LLM status"""
    health_status = {
        "status": "healthy",
        "service": "email-productivity-agent",
        "database": None,
        "llm": None
    }
    
    # Check database connection
    try:
        db_status = await SupabaseClient.test_connection()
        health_status["database"] = "connected" if db_status else "disconnected"
    except Exception as e:
        logger.warning(f"Database health check failed: {str(e)}")
        health_status["database"] = "error"
        health_status["status"] = "degraded"
    
    # Check LLM connection - test with actual API call
    try:
        if llm and llm.model:
            # Test with a simple API call to verify it actually works
            try:
                test_response = await llm.generate_content("Say 'OK' if you can read this.", temperature=0.1)
                health_status["llm"] = f"connected (model: {llm.model_name})"
                logger.info(f"LLM health check passed with model: {llm.model_name}")
            except Exception as api_error:
                health_status["llm"] = f"error: {str(api_error)[:100]}"
                health_status["status"] = "degraded"
                logger.error(f"LLM API call failed: {str(api_error)}")
        else:
            health_status["llm"] = "disconnected (model not initialized)"
            health_status["status"] = "degraded"
    except Exception as e:
        logger.warning(f"LLM health check failed: {str(e)}")
        health_status["llm"] = f"error: {str(e)[:100]}"
        health_status["status"] = "degraded"
    
    return HealthResponse(**health_status)

