from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import datetime
try:
    from supabase import Client
except ImportError:
    Client = None
from app.schemas import (
    DraftCreate,
    DraftResponse,
    DraftUpdate,
    DraftGenerateRequest,
    DraftGenerateResponse,
    DraftSaveRequest
)
from app.db import get_db
from app.llm import get_llm, GeminiClient
from app.services.draft_service import DraftService
import logging
import uuid
import json

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/drafts/generate", response_model=DraftGenerateResponse)
async def generate_draft(
    request: DraftGenerateRequest,
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """Generate an email draft using AI agent"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        if not llm:
            raise HTTPException(status_code=503, detail="LLM service not available")
        
        # Check if email is spam or scam - prevent draft generation
        email_result = db.table("emails").select("category").eq("id", request.email_id).execute()
        if email_result.data:
            email_category = email_result.data[0].get("category", "").lower()
            if email_category in ["spam", "scam"]:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot generate drafts for spam or scam emails. It is not recommended to reply to suspicious emails."
                )
        
        logger.info(f"Generating draft for email {request.email_id} with tone: {request.tone}")
        
        # Create draft service
        draft_service = DraftService(db=db, llm=llm)
        
        # Generate draft
        result = await draft_service.generate_draft(request.email_id, request.tone)
        
        logger.info(f"Successfully generated draft for email {request.email_id}")
        return DraftGenerateResponse(**result)
    except ValueError as e:
        logger.error(f"Value error generating draft: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating draft: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate draft: {str(e)}")

@router.post("/drafts/save", response_model=DraftResponse)
async def save_draft(
    request: DraftSaveRequest,
    db: Optional[Client] = Depends(get_db)
):
    """Save a draft to the database"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        logger.info(f"Saving draft for email {request.email_id}")
        
        # Prepare draft data
        draft_data = {
            "id": str(uuid.uuid4()),
            "email_id": request.email_id,
            "subject": request.subject,
            "body": request.body,
            "metadata": json.dumps(request.metadata) if request.metadata else None,
            "status": "draft",
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Insert draft
        result = db.table("drafts").insert(draft_data).execute()
        if not result.data:
            raise HTTPException(status_code=500, detail="Failed to save draft")
        
        # Convert metadata back for response
        response_data = result.data[0].copy()
        if isinstance(response_data.get("metadata"), str):
            try:
                response_data["metadata"] = json.loads(response_data["metadata"])
            except json.JSONDecodeError:
                response_data["metadata"] = {}
        elif response_data.get("metadata") is None:
            response_data["metadata"] = {}
        
        # Convert timestamp
        if isinstance(response_data.get("created_at"), str):
            try:
                timestamp_str = response_data["created_at"].replace("Z", "+00:00")
                response_data["created_at"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                response_data["created_at"] = datetime.fromisoformat(response_data["created_at"].split("+")[0].split("Z")[0])
        
        logger.info(f"Successfully saved draft: {response_data['id']}")
        return DraftResponse(**response_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving draft: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to save draft: {str(e)}")

@router.get("/drafts", response_model=List[DraftResponse])
async def get_drafts(
    email_id: Optional[str] = None,
    status: Optional[str] = None,
    db: Optional[Client] = Depends(get_db)
):
    """Get all drafts, optionally filtered by email_id or status"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        query = db.table("drafts").select("*")
        
        if email_id:
            query = query.eq("email_id", email_id)
        if status:
            query = query.eq("status", status)
        
        result = query.order("created_at", desc=True).execute()
        
        drafts = []
        for item in result.data:
            # Convert metadata
            if isinstance(item.get("metadata"), str):
                try:
                    item["metadata"] = json.loads(item["metadata"])
                except json.JSONDecodeError:
                    item["metadata"] = {}
            elif item.get("metadata") is None:
                item["metadata"] = {}
            
            # Convert timestamp
            if isinstance(item.get("created_at"), str):
                try:
                    timestamp_str = item["created_at"].replace("Z", "+00:00")
                    item["created_at"] = datetime.fromisoformat(timestamp_str)
                except ValueError:
                    item["created_at"] = datetime.fromisoformat(item["created_at"].split("+")[0].split("Z")[0])
            
            drafts.append(DraftResponse(**item))
        
        logger.info(f"Retrieved {len(drafts)} drafts")
        return drafts
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching drafts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch drafts: {str(e)}")

@router.get("/drafts/{draft_id}", response_model=DraftResponse)
async def get_draft(draft_id: str, db: Optional[Client] = Depends(get_db)):
    """Get a specific draft"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        result = db.table("drafts").select("*").eq("id", draft_id).execute()
        if not result.data:
            logger.warning(f"Draft not found: {draft_id}")
            raise HTTPException(status_code=404, detail="Draft not found")
        
        item = result.data[0]
        
        # Convert metadata
        if isinstance(item.get("metadata"), str):
            try:
                item["metadata"] = json.loads(item["metadata"])
            except json.JSONDecodeError:
                item["metadata"] = {}
        elif item.get("metadata") is None:
            item["metadata"] = {}
        
        # Convert timestamp
        if isinstance(item.get("created_at"), str):
            try:
                timestamp_str = item["created_at"].replace("Z", "+00:00")
                item["created_at"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                item["created_at"] = datetime.fromisoformat(item["created_at"].split("+")[0].split("Z")[0])
        
        logger.info(f"Retrieved draft: {draft_id}")
        return DraftResponse(**item)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching draft {draft_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch draft: {str(e)}")

@router.post("/drafts", response_model=DraftResponse)
async def create_draft(draft: DraftCreate, db: Optional[Client] = Depends(get_db)):
    """Create a new email draft (legacy endpoint, use /drafts/save instead)"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        draft_data = {
            "id": str(uuid.uuid4()),
            "email_id": draft.email_id,
            "subject": draft.subject,
            "body": draft.body,
            "metadata": json.dumps(draft.metadata) if draft.metadata else None,
            "status": "draft",
            "created_at": datetime.utcnow().isoformat()
        }
        
        result = db.table("drafts").insert(draft_data).execute()
        if not result.data:
            raise HTTPException(status_code=500, detail="Failed to create draft")
        
        # Convert metadata and timestamp for response
        response_data = result.data[0].copy()
        if isinstance(response_data.get("metadata"), str):
            try:
                response_data["metadata"] = json.loads(response_data["metadata"])
            except json.JSONDecodeError:
                response_data["metadata"] = {}
        elif response_data.get("metadata") is None:
            response_data["metadata"] = {}
        
        if isinstance(response_data.get("created_at"), str):
            try:
                timestamp_str = response_data["created_at"].replace("Z", "+00:00")
                response_data["created_at"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                response_data["created_at"] = datetime.fromisoformat(response_data["created_at"].split("+")[0].split("Z")[0])
        
        return DraftResponse(**response_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating draft: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create draft: {str(e)}")

@router.put("/drafts/{draft_id}", response_model=DraftResponse)
async def update_draft(
    draft_id: str,
    draft_update: DraftUpdate,
    db: Optional[Client] = Depends(get_db)
):
    """Update an email draft"""
    try:
        update_data = {k: v for k, v in draft_update.model_dump().items() if v is not None}
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        result = db.table("drafts").update(update_data).eq("id", draft_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Draft not found")
        return DraftResponse(**result.data[0])
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating draft: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update draft: {str(e)}")

@router.delete("/drafts/{draft_id}")
async def delete_draft(draft_id: str, db: Optional[Client] = Depends(get_db)):
    """Delete an email draft"""
    try:
        result = db.table("drafts").delete().eq("id", draft_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Draft not found")
        return {"message": "Draft deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting draft: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete draft: {str(e)}")

@router.post("/drafts/{draft_id}/send")
async def send_draft(draft_id: str, db: Optional[Client] = Depends(get_db)):
    """
    Mark a draft as sent.
    
    IMPORTANT: This endpoint does NOT actually send emails.
    It only marks the draft status as 'sent' in the database.
    Actual email sending must be handled by a separate email service.
    """
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        logger.warning(f"Marking draft {draft_id} as sent - NO ACTUAL EMAIL WILL BE SENT")
        
        update_data = {
            "status": "sent",
            "sent_at": datetime.utcnow().isoformat()
        }
        result = db.table("drafts").update(update_data).eq("id", draft_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Draft not found")
        
        # Convert for response
        response_data = result.data[0].copy()
        if isinstance(response_data.get("metadata"), str):
            try:
                response_data["metadata"] = json.loads(response_data["metadata"])
            except json.JSONDecodeError:
                response_data["metadata"] = {}
        
        if isinstance(response_data.get("created_at"), str):
            try:
                timestamp_str = response_data["created_at"].replace("Z", "+00:00")
                response_data["created_at"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                response_data["created_at"] = datetime.fromisoformat(response_data["created_at"].split("+")[0].split("Z")[0])
        
        logger.info(f"Draft {draft_id} marked as sent (no email actually sent)")
        return {
            "message": "Draft marked as sent (no email actually sent - this is a draft system only)",
            "draft": DraftResponse(**response_data)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error marking draft as sent: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to mark draft as sent: {str(e)}")

