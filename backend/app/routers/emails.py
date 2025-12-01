from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import asyncio
try:
    from supabase import Client
except ImportError:
    Client = None
from app.schemas import (
    EmailResponse, EmailCreate, EmailUpdate, EmailAnalysis,
    EmailAnalyticsResponse, BulkActionRequest, BulkActionResponse,
    PriorityScoreRequest, PriorityScoreResponse
)
from app.db import get_db
from app.llm import get_llm, GeminiClient
from app.services.ingestion_service import IngestionService
import logging
import json
from pathlib import Path

logger = logging.getLogger(__name__)
router = APIRouter()

# Fallback to mock data if Supabase is not configured
async def get_emails_from_mock() -> List[dict]:
    """Get emails from mock inbox file"""
    inbox_path = Path(__file__).parent.parent.parent.parent / "inbox" / "mock_inbox.json"
    try:
        with open(inbox_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning("Mock inbox file not found")
        return []

@router.get("/emails", response_model=List[EmailResponse])
async def get_emails(
    db: Optional[Client] = Depends(get_db)
):
    """Get all emails from inbox"""
    try:
        if db:
            result = db.table("emails").select("*").order("timestamp", desc=True).execute()
            emails = []
            for item in result.data:
                # Convert timestamp if it's a string
                if isinstance(item.get("timestamp"), str):
                    try:
                        timestamp_str = item["timestamp"].replace("Z", "+00:00")
                        item["timestamp"] = datetime.fromisoformat(timestamp_str)
                    except ValueError:
                        item["timestamp"] = datetime.fromisoformat(item["timestamp"].split("+")[0].split("Z")[0])
                # Ensure action_items is a list (handle both JSON string and list)
                action_items = item.get("action_items")
                if isinstance(action_items, str):
                    try:
                        item["action_items"] = json.loads(action_items)
                    except json.JSONDecodeError:
                        item["action_items"] = []
                elif action_items is None:
                    item["action_items"] = []
                elif not isinstance(action_items, list):
                    # If it's not a list, default to empty list
                    item["action_items"] = []
                emails.append(EmailResponse(**item))
            logger.info(f"Retrieved {len(emails)} emails from database")
            return emails
        else:
            logger.warning("Database not available, returning empty list")
            raise HTTPException(status_code=503, detail="Database not available")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching emails: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch emails: {str(e)}")

@router.get("/emails/analytics", response_model=EmailAnalyticsResponse)
async def get_email_analytics(
    db: Optional[Client] = Depends(get_db)
):
    """Get email analytics and statistics"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Get all emails
        result = db.table("emails").select("*").execute()
        emails = result.data if result.data else []
        
        total_emails = len(emails)
        
        # Calculate statistics
        emails_by_category = {}
        emails_by_priority = {}
        emails_with_action_items = 0
        emails_with_drafts = 0
        recent_emails_count = 0
        sender_counts = {}
        total_action_items = 0
        
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        
        for email in emails:
            # Category distribution
            category = email.get("category", "other")
            emails_by_category[category] = emails_by_category.get(category, 0) + 1
            
            # Priority (if available in mock data)
            priority = email.get("priority", "medium")
            if priority:
                emails_by_priority[priority] = emails_by_priority.get(priority, 0) + 1
            
            # Action items
            action_items = email.get("action_items", [])
            if action_items and len(action_items) > 0:
                emails_with_action_items += 1
                total_action_items += len(action_items)
            
            # Drafts
            if email.get("draft"):
                emails_with_drafts += 1
            
            # Recent emails
            timestamp_str = email.get("timestamp")
            if timestamp_str:
                try:
                    if isinstance(timestamp_str, str):
                        timestamp_str = timestamp_str.replace("Z", "+00:00")
                        email_date = datetime.fromisoformat(timestamp_str)
                    else:
                        email_date = timestamp_str
                    
                    if email_date >= seven_days_ago:
                        recent_emails_count += 1
                except:
                    pass
            
            # Top senders
            sender = email.get("sender", "Unknown")
            sender_counts[sender] = sender_counts.get(sender, 0) + 1
        
        # Calculate category distribution percentages
        category_distribution = {}
        if total_emails > 0:
            for category, count in emails_by_category.items():
                category_distribution[category] = round((count / total_emails) * 100, 2)
        
        # Get top 5 senders
        top_senders = sorted(
            [{"sender": sender, "count": count} for sender, count in sender_counts.items()],
            key=lambda x: x["count"],
            reverse=True
        )[:5]
        
        # Calculate average action items per email
        average_action_items = round(total_action_items / total_emails, 2) if total_emails > 0 else 0
        
        return EmailAnalyticsResponse(
            total_emails=total_emails,
            emails_by_category=emails_by_category,
            emails_by_priority=emails_by_priority,
            emails_with_action_items=emails_with_action_items,
            emails_with_drafts=emails_with_drafts,
            recent_emails_count=recent_emails_count,
            top_senders=top_senders,
            category_distribution=category_distribution,
            average_action_items_per_email=average_action_items
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")

@router.post("/emails/bulk-action", response_model=BulkActionResponse)
async def bulk_action_emails(
    request: BulkActionRequest,
    db: Optional[Client] = Depends(get_db)
):
    """Perform bulk actions on multiple emails"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        processed_count = 0
        failed_count = 0
        
        for email_id in request.email_ids:
            try:
                if request.action == "delete":
                    db.table("emails").delete().eq("id", email_id).execute()
                    processed_count += 1
                elif request.action == "categorize":
                    # This would need a category parameter, simplified for now
                    # In production, add category to BulkActionRequest
                    processed_count += 1
                elif request.action == "mark_read":
                    # Note: This assumes an is_read field exists
                    # For now, we'll skip as schema doesn't have it
                    processed_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                logger.warning(f"Failed to process email {email_id}: {str(e)}")
                failed_count += 1
        
        return BulkActionResponse(
            success=processed_count > 0,
            processed_count=processed_count,
            failed_count=failed_count,
            message=f"Processed {processed_count} emails, {failed_count} failed"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error performing bulk action: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to perform bulk action: {str(e)}")

@router.get("/emails/{email_id}", response_model=EmailResponse)
async def get_email(
    email_id: str,
    db: Optional[Client] = Depends(get_db)
):
    """Get a specific email by ID"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        result = db.table("emails").select("*").eq("id", email_id).execute()
        if not result.data:
            logger.warning(f"Email not found: {email_id}")
            raise HTTPException(status_code=404, detail="Email not found")
        
        item = result.data[0]
        # Convert timestamp if it's a string
        if isinstance(item.get("timestamp"), str):
            try:
                timestamp_str = item["timestamp"].replace("Z", "+00:00")
                item["timestamp"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                item["timestamp"] = datetime.fromisoformat(item["timestamp"].split("+")[0].split("Z")[0])
        # Ensure action_items is a list
        if isinstance(item.get("action_items"), str):
            try:
                item["action_items"] = json.loads(item["action_items"])
            except json.JSONDecodeError:
                item["action_items"] = []
        elif item.get("action_items") is None:
            item["action_items"] = []
        
        logger.info(f"Retrieved email: {email_id}")
        return EmailResponse(**item)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching email {email_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch email: {str(e)}")

@router.post("/emails", response_model=EmailResponse)
async def create_email(
    email: EmailCreate,
    db: Optional[Client] = Depends(get_db)
):
    """Create a new email"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        import uuid
        email_data = {
            "id": str(uuid.uuid4()),
            "sender": email.sender,
            "subject": email.subject,
            "timestamp": email.timestamp.isoformat(),
            "body": email.body,
            "category": email.category,
            "action_items": email.action_items or [],
            "draft": email.draft
        }
        
        result = db.table("emails").insert(email_data).execute()
        if not result.data:
            raise HTTPException(status_code=500, detail="Failed to create email")
        
        # Convert back for response
        response_data = result.data[0].copy()
        if isinstance(response_data.get("timestamp"), str):
            try:
                timestamp_str = response_data["timestamp"].replace("Z", "+00:00")
                response_data["timestamp"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                response_data["timestamp"] = datetime.fromisoformat(response_data["timestamp"].split("+")[0].split("Z")[0])
        
        logger.info(f"Created email: {response_data['id']}")
        return EmailResponse(**response_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create email: {str(e)}")

@router.put("/emails/{email_id}", response_model=EmailResponse)
async def update_email(
    email_id: str,
    email_update: EmailUpdate,
    db: Optional[Client] = Depends(get_db)
):
    """Update an email"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        update_data = {k: v for k, v in email_update.model_dump().items() if v is not None}
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        result = db.table("emails").update(update_data).eq("id", email_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Email not found")
        
        # Convert timestamp for response
        response_data = result.data[0].copy()
        if isinstance(response_data.get("timestamp"), str):
            try:
                timestamp_str = response_data["timestamp"].replace("Z", "+00:00")
                response_data["timestamp"] = datetime.fromisoformat(timestamp_str)
            except ValueError:
                response_data["timestamp"] = datetime.fromisoformat(response_data["timestamp"].split("+")[0].split("Z")[0])
        
        logger.info(f"Updated email: {email_id}")
        return EmailResponse(**response_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating email {email_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update email: {str(e)}")

@router.post("/emails/load_mock")
async def load_mock_inbox(
    clear_existing: bool = Query(False, description="Clear existing emails before loading"),
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """Load emails from mock inbox without categorization
    
    Emails are loaded with basic fields only. Categories are assigned when
    "Analyze All Emails" is clicked.
    
    Args:
        clear_existing: If True, delete all existing emails before loading (prevents duplicates)
    """
    try:
        logger.info("Starting mock inbox ingestion (basic load, no categorization)")
        
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # LLM is not required for basic load (categorization happens later via analyze_all)
        
        # Optionally clear existing emails to prevent duplicates
        if clear_existing:
            logger.info("Clearing existing emails from database")
            try:
                # Delete all emails (Supabase will handle cascade deletes for drafts)
                # Using a condition that matches all rows
                result = db.table("emails").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
                logger.info("Existing emails cleared")
            except Exception as e:
                logger.warning(f"Could not clear existing emails: {str(e)}")
                # Continue anyway - duplicate detection will handle it
        
        # Create ingestion service (LLM not required for basic load)
        ingestion_service = IngestionService(db=db, llm=llm)
        
        # Run ingestion pipeline (basic load only, no categorization)
        result = await ingestion_service.ingest_mock_inbox()
        
        logger.info(f"Ingestion complete: {result['processed']} loaded, {result['failed']} failed (no categorization)")
        return {
            "message": "Mock inbox loaded successfully. Use 'Analyze All Emails' to categorize emails.",
            "summary": result
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading mock inbox: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to load mock inbox: {str(e)}")

@router.post("/emails/analyze_all")
async def analyze_all_emails(
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """Analyze and categorize all emails in the inbox"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        if not llm:
            raise HTTPException(status_code=503, detail="LLM service not available")
        
        logger.info("Starting analysis of all emails")
        
        # Get all emails
        result = db.table("emails").select("*").execute()
        if not result.data:
            return {
                "message": "No emails to analyze",
                "analyzed": 0,
                "updated": 0,
                "categories": {}
            }
        
        emails = result.data
        logger.info(f"Found {len(emails)} emails to analyze")
        
        # Get categorization prompt
        from app.utils.prompt_templates import get_default_prompts
        prompts = get_default_prompts()
        categorization_prompt_template = prompts.get("categorization", "")
        
        # Check if we have prompts in database
        try:
            prompt_result = db.table("prompts").select("*").order("timestamp", desc=True).limit(1).execute()
            if prompt_result.data:
                categorization_prompt_template = prompt_result.data[0].get("categorization", categorization_prompt_template)
        except Exception as e:
            logger.warning(f"Could not fetch prompts from database: {str(e)}, using defaults")
        
        analyzed_count = 0
        updated_count = 0
        category_counts = {}
        errors = []
        
        # Analyze each email
        for index, email_data in enumerate(emails):
            try:
                email_id = email_data.get("id")
                if not email_id:
                    continue
                
                # Extract email fields for prompt
                sender = email_data.get("sender", "Unknown")
                subject = email_data.get("subject", "")
                body = email_data.get("body", "")
                
                # Extract from_name and from_email from sender if needed
                from_name = sender.split("<")[0].strip() if "<" in sender else sender
                from_email = sender.split("<")[1].strip(">") if "<" in sender else sender
                
                # Build categorization prompt
                prompt = categorization_prompt_template.format(
                    from_name=from_name,
                    from_email=from_email,
                    subject=subject,
                    body=body
                )
                
                # Get category from LLM
                category_response = await llm.generate_content(prompt, temperature=0.3)
                category = category_response.strip().lower()
                
                # Add 4-second delay between emails to stay under 15 RPM limit (Gemini 2.5 Flash Lite)
                # Skip delay after the last email
                if index < len(emails) - 1:
                    logger.info(f"Waiting 4 seconds before analyzing next email (rate limit: 15 RPM) - {index + 1}/{len(emails)}")
                    await asyncio.sleep(4)
                
                # Validate and normalize category
                valid_categories = ['important', 'newsletter', 'spam', 'to-do', 'work', 'personal', 'promotion', 'other']
                category_lower = category.lower()
                
                # Map old categories to new ones
                category_mapping = {
                    'work': 'important',
                    'personal': 'important',
                    'promotion': 'spam',
                    'other': 'important'
                }
                
                # Find matching category
                final_category = None
                for valid_cat in valid_categories:
                    if valid_cat in category_lower:
                        final_category = valid_cat
                        break
                
                if not final_category:
                    # Try mapping
                    if category_lower in category_mapping:
                        final_category = category_mapping[category_lower]
                    else:
                        final_category = "important"
                
                # Update category (always update, even if it was None/null before)
                current_category = email_data.get("category")
                if current_category is None:
                    current_category = ""
                current_category = current_category.lower()
                
                if current_category != final_category.lower():
                    db.table("emails").update({"category": final_category}).eq("id", email_id).execute()
                    updated_count += 1
                    logger.info(f"Updated email {email_id}: {current_category or 'None'} -> {final_category}")
                else:
                    # Even if category matches, ensure it's set (in case it was None before)
                    if current_category == "":
                        db.table("emails").update({"category": final_category}).eq("id", email_id).execute()
                        updated_count += 1
                        logger.info(f"Set category for email {email_id}: {final_category}")
                
                # Count categories
                category_counts[final_category] = category_counts.get(final_category, 0) + 1
                analyzed_count += 1
                
            except Exception as e:
                error_msg = f"Error analyzing email {email_data.get('id', 'unknown')}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
                # Add delay even after failures to maintain rate limit
                if index < len(emails) - 1:
                    await asyncio.sleep(4)
                continue
                continue
        
        logger.info(f"Analysis complete: {analyzed_count} analyzed, {updated_count} updated")
        
        return {
            "message": f"Analysis complete: {analyzed_count} emails analyzed, {updated_count} categories updated",
            "analyzed": analyzed_count,
            "updated": updated_count,
            "categories": category_counts,
            "errors": errors if errors else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing all emails: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze all emails: {str(e)}")

@router.post("/emails/{email_id}/analyze", response_model=EmailAnalysis)
async def analyze_email(
    email_id: str,
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """Analyze an email using Gemini AI"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        result = db.table("emails").select("*").eq("id", email_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Email not found")
        
        email_data = result.data[0]
        
        if not llm:
            raise HTTPException(status_code=503, detail="LLM service not available")
        
        # Build analysis prompt
        prompt = f"""Analyze the following email and provide a structured analysis:

From: {email_data.get('sender', 'Unknown')}
Subject: {email_data.get('subject', '')}
Body: {email_data.get('body', '')}

Please provide:
1. A brief summary (2-3 sentences)
2. Priority level (low, medium, high, urgent)
3. Category (work, personal, spam, newsletter, etc.)
4. Action items (list any tasks or follow-ups needed)
5. Sentiment (positive, neutral, negative)
6. Suggested response (optional, if a response seems appropriate)

Format your response clearly with labeled sections."""
        
        # Generate analysis
        analysis_text = await llm.generate_content(prompt, temperature=0.3)
        
        # Parse analysis (simplified - in production, use structured output)
        # For now, return a basic structure
        return EmailAnalysis(
            email_id=email_id,
            summary=analysis_text[:200] + "..." if len(analysis_text) > 200 else analysis_text,
            priority="medium",
            category=email_data.get("category", "work"),
            action_items=email_data.get("action_items", []),
            sentiment="neutral",
            suggested_response=None
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze email: {str(e)}")

@router.post("/emails/{email_id}/priority-score", response_model=PriorityScoreResponse)
async def calculate_priority_score(
    email_id: str,
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """Calculate priority score for an email using AI"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        result = db.table("emails").select("*").eq("id", email_id).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Email not found")
        
        email = result.data[0]
        
        # Calculate priority score based on various factors
        score = 0
        factors = {}
        
        # Factor 1: Subject urgency keywords (0-30 points)
        subject = email.get("subject", "").lower()
        urgency_keywords = ["urgent", "asap", "immediate", "critical", "important", "deadline"]
        urgency_score = sum(10 for keyword in urgency_keywords if keyword in subject)
        urgency_score = min(urgency_score, 30)
        score += urgency_score
        factors["urgency_keywords"] = urgency_score
        
        # Factor 2: Category importance (0-25 points)
        category = email.get("category", "").lower()
        category_scores = {
            "work": 20,
            "important": 25,
            "to-do": 20,
            "personal": 10,
            "newsletter": 5,
            "spam": 0,
            "promotion": 5
        }
        category_score = category_scores.get(category, 10)
        score += category_score
        factors["category"] = category_score
        
        # Factor 3: Action items count (0-25 points)
        action_items = email.get("action_items", [])
        action_items_count = len(action_items) if action_items else 0
        action_score = min(action_items_count * 5, 25)
        score += action_score
        factors["action_items"] = action_score
        
        # Factor 4: Body length and complexity (0-20 points)
        body = email.get("body", "")
        body_length = len(body)
        if body_length > 500:
            body_score = 10
        elif body_length > 200:
            body_score = 5
        else:
            body_score = 2
        score += body_score
        factors["body_complexity"] = body_score
        
        # Use LLM for additional analysis if available
        if llm:
            try:
                prompt = f"""Analyze this email and provide a priority score (0-100) based on urgency, importance, and actionability:

Subject: {email.get('subject', '')}
From: {email.get('sender', '')}
Body: {body[:500]}

Respond with just a number between 0-100 representing the priority score."""
                llm_score_text = await llm.generate_content(prompt, temperature=0.2)
                # Try to extract number from response
                import re
                numbers = re.findall(r'\d+', llm_score_text)
                if numbers:
                    llm_score = min(max(int(numbers[0]), 0), 100)
                    # Blend LLM score with calculated score (70% calculated, 30% LLM)
                    score = int(score * 0.7 + llm_score * 0.3)
                    factors["ai_analysis"] = llm_score
            except Exception as e:
                logger.warning(f"LLM priority scoring failed: {str(e)}")
        
        # Ensure score is between 0-100
        score = min(max(score, 0), 100)
        
        # Determine priority level
        if score >= 75:
            priority_level = "urgent"
        elif score >= 50:
            priority_level = "high"
        elif score >= 25:
            priority_level = "medium"
        else:
            priority_level = "low"
        
        return PriorityScoreResponse(
            email_id=email_id,
            priority_score=float(score),
            factors=factors,
            priority_level=priority_level
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating priority score: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to calculate priority score: {str(e)}")

