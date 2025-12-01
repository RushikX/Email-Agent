from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import datetime
try:
    from supabase import Client
except ImportError:
    Client = None
from app.schemas import PromptCreate, PromptResponse, PromptUpdate
from app.db import get_db
from app.utils.prompt_templates import get_default_prompts
import logging
import uuid

logger = logging.getLogger(__name__)
router = APIRouter()

async def ensure_default_prompts(db: Client) -> None:
    """Ensure default prompts exist in the database"""
    try:
        # Check if any prompts exist
        result = db.table("prompts").select("id").limit(1).execute()
        
        if not result.data:
            # No prompts exist, create default ones
            default_prompts = get_default_prompts()
            default_prompt_data = {
                "id": str(uuid.uuid4()),
                "categorization": default_prompts["categorization"],
                "action_item": default_prompts["action_item"],
                "auto_reply": default_prompts["auto_reply"],
                "timestamp": datetime.utcnow().isoformat()
            }
            db.table("prompts").insert(default_prompt_data).execute()
            logger.info("Default prompts created")
    except Exception as e:
        logger.warning(f"Could not ensure default prompts: {str(e)}")

@router.get("/prompts", response_model=List[PromptResponse])
async def get_prompts(db: Optional[Client] = Depends(get_db)):
    """Get all prompt templates"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Ensure default prompts exist
        await ensure_default_prompts(db)
        
        result = db.table("prompts").select("*").order("timestamp", desc=True).execute()
        prompts = []
        for item in result.data:
            # Convert timestamp if it's a string
            if isinstance(item.get("timestamp"), str):
                try:
                    # Handle ISO format with or without timezone
                    timestamp_str = item["timestamp"].replace("Z", "+00:00")
                    item["timestamp"] = datetime.fromisoformat(timestamp_str)
                except ValueError:
                    # Fallback: try parsing without timezone
                    item["timestamp"] = datetime.fromisoformat(item["timestamp"].split("+")[0].split("Z")[0])
            prompts.append(PromptResponse(**item))
        return prompts
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching prompts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch prompts: {str(e)}")

@router.post("/prompts", response_model=PromptResponse)
async def create_prompt(prompt: PromptCreate, db: Optional[Client] = Depends(get_db)):
    """Create a new prompt template"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        prompt_data = {
            "id": str(uuid.uuid4()),
            "categorization": prompt.categorization,
            "action_item": prompt.action_item,
            "auto_reply": prompt.auto_reply,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        result = db.table("prompts").insert(prompt_data).execute()
        if not result.data:
            raise HTTPException(status_code=500, detail="Failed to create prompt")
        
        # Convert timestamp for response
        response_data = result.data[0].copy()
        if isinstance(response_data.get("timestamp"), str):
            try:
                timestamp_str = response_data["timestamp"].replace("Z", "+00:00")
                response_data["timestamp"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                response_data["timestamp"] = datetime.fromisoformat(response_data["timestamp"].split("+")[0].split("Z")[0])
        
        return PromptResponse(**response_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating prompt: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create prompt: {str(e)}")

@router.put("/prompts/{prompt_id}", response_model=PromptResponse)
async def update_prompt(
    prompt_id: str,
    prompt_update: PromptUpdate,
    db: Optional[Client] = Depends(get_db)
):
    """Update a prompt template"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        update_data = {k: v for k, v in prompt_update.model_dump().items() if v is not None}
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        # Add timestamp update
        update_data["timestamp"] = datetime.utcnow().isoformat()
        
        result = db.table("prompts").update(update_data).eq("id", prompt_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Prompt not found")
        
        # Convert timestamp for response
        response_data = result.data[0].copy()
        if isinstance(response_data.get("timestamp"), str):
            try:
                timestamp_str = response_data["timestamp"].replace("Z", "+00:00")
                response_data["timestamp"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                response_data["timestamp"] = datetime.fromisoformat(response_data["timestamp"].split("+")[0].split("Z")[0])
        
        return PromptResponse(**response_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating prompt: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update prompt: {str(e)}")

