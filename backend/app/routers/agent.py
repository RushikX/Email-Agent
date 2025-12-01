from fastapi import APIRouter, HTTPException, Depends
from typing import Optional, List
try:
    from supabase import Client
except ImportError:
    Client = None
from app.schemas import (
    AgentAnalyzeRequest,
    AgentAnalyzeResponse,
    AgentGenerateDraftRequest,
    AgentGenerateDraftResponse,
    AgentQueryRequest,
    AgentQueryResponse,
    DraftCreate
)
from app.db import get_db
from app.llm import get_llm, GeminiClient
from app.services.agent_service import AgentService
import logging
import uuid

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/agent/analyze", response_model=AgentAnalyzeResponse)
async def analyze_email(
    request: AgentAnalyzeRequest,
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """Analyze an email using AI agent"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Get email from database
        email_result = db.table("emails").select("*").eq("id", request.email_id).execute()
        if not email_result.data:
            raise HTTPException(status_code=404, detail="Email not found")
        
        email = email_result.data[0]
        
        # Extract sender (handle both old and new schema)
        sender = email.get('sender') or f"{email.get('from_name', 'Unknown')} <{email.get('from_email', '')}>"
        subject = email.get('subject', '')
        body = email.get('body', '')
        
        # Build analysis prompt based on analysis type
        if request.analysis_type == "summary":
            prompt = f"Provide a brief summary (2-3 sentences) of this email:\n\nFrom: {sender}\nSubject: {subject}\nBody: {body}"
        elif request.analysis_type == "priority":
            prompt = f"Analyze the priority level (low, medium, high, urgent) of this email:\n\nFrom: {sender}\nSubject: {subject}\nBody: {body}"
        elif request.analysis_type == "sentiment":
            prompt = f"Analyze the sentiment (positive, neutral, negative) of this email:\n\nFrom: {sender}\nSubject: {subject}\nBody: {body}"
        else:  # full analysis
            prompt = f"""Analyze the following email comprehensively:

From: {sender}
Subject: {subject}
Body: {body}

Provide:
1. A brief summary (2-3 sentences)
2. Priority level (low, medium, high, urgent)
3. Category (work, personal, spam, newsletter, etc.)
4. Action items (list any tasks or follow-ups needed)
5. Sentiment (positive, neutral, negative)
6. Suggested response (if appropriate)

Format your response clearly with labeled sections."""
        
        # Generate analysis using LLM (with fallback if LLM unavailable)
        analysis_text = None
        if llm:
            try:
                analysis_text = await llm.generate_content(prompt, temperature=0.3)
            except Exception as e:
                logger.warning(f"LLM generation failed, using fallback: {str(e)}")
        
        # Fallback analysis if LLM unavailable
        if not analysis_text:
            logger.info("Using fallback analysis (LLM unavailable)")
            if request.analysis_type == "summary":
                sentences = [s.strip() for s in body.split('.') if s.strip()]
                summary = '. '.join(sentences[:2]) + ('.' if sentences else '')
                analysis_text = f"(Fallback Analysis - LLM unavailable)\n\nSummary: {summary or 'No content to summarize.'}"
            elif request.analysis_type == "priority":
                text = f"{subject}\n{body}".lower()
                urgent_keywords = ["urgent", "asap", "immediate", "critical", "important", "high priority"]
                is_urgent = any(k in text for k in urgent_keywords)
                priority = "high" if is_urgent else "medium"
                analysis_text = f"(Fallback Analysis - LLM unavailable)\n\nPriority: {priority}\nReason: {'Found urgent keywords' if is_urgent else 'No urgent keywords detected'}"
            elif request.analysis_type == "sentiment":
                text = f"{subject}\n{body}".lower()
                positive_words = ["thank", "appreciate", "great", "excellent", "happy", "pleased"]
                negative_words = ["problem", "issue", "concern", "disappointed", "unhappy", "urgent"]
                sentiment = "positive" if any(w in text for w in positive_words) else ("negative" if any(w in text for w in negative_words) else "neutral")
                analysis_text = f"(Fallback Analysis - LLM unavailable)\n\nSentiment: {sentiment}"
            else:  # full analysis
                analysis_text = f"""(Fallback Analysis - LLM unavailable)

1. Summary: {subject} - {body[:100]}...
2. Priority: Medium (heuristic-based)
3. Category: {email.get('category', 'other')}
4. Action Items: {', '.join(email.get('action_items', [])[:3]) if email.get('action_items') else 'None detected'}
5. Sentiment: Neutral (heuristic-based)
6. Suggested Response: Review email content and respond as appropriate.

Note: This is a fallback analysis. For AI-powered analysis, please ensure the Gemini API is configured correctly."""
        
        # Parse analysis (simplified - in production, use structured output)
        analysis = {
            "raw_analysis": analysis_text,
            "analysis_type": request.analysis_type
        }
        
        return AgentAnalyzeResponse(
            email_id=request.email_id,
            analysis=analysis,
            analysis_type=request.analysis_type
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze email: {str(e)}")

@router.post("/agent/generate-draft", response_model=AgentGenerateDraftResponse)
async def generate_draft(
    request: AgentGenerateDraftRequest,
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """Generate an email draft using AI agent"""
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Get original email
        email_result = db.table("emails").select("*").eq("id", request.email_id).execute()
        if not email_result.data:
            raise HTTPException(status_code=404, detail="Email not found")
        
        email = email_result.data[0]
        
        # Build draft generation prompt
        length_instruction = {
            "short": "Keep the response brief (2-3 sentences)",
            "medium": "Write a medium-length response (1-2 paragraphs)",
            "long": "Write a detailed response (2-3 paragraphs)"
        }.get(request.length, "Write a medium-length response")
        
        tone_instruction = {
            "professional": "Use a professional and formal tone",
            "casual": "Use a casual and friendly tone",
            "friendly": "Use a warm and friendly tone"
        }.get(request.tone, "Use a professional tone")
        
        # Extract sender (handle both old and new schema)
        sender = email.get('sender') or f"{email.get('from_name', 'Unknown')} <{email.get('from_email', '')}>"
        subject = email.get('subject', '')
        body = email.get('body', '')
        
        prompt = f"""Generate an email response to the following email:

Original Email:
From: {sender}
Subject: {subject}
Body: {body}

Requirements:
- {tone_instruction}
- {length_instruction}
- Address the key points from the original email
- Include a subject line

Provide the response in this format:
Subject: [subject line]
Body: [email body]"""
        
        # Generate draft using LLM (with fallback if LLM unavailable)
        draft_text = None
        if llm:
            try:
                draft_text = await llm.generate_content(prompt, temperature=0.7)
            except Exception as e:
                logger.warning(f"LLM generation failed, using fallback: {str(e)}")
        
        # Fallback draft if LLM unavailable
        if not draft_text:
            logger.info("Using fallback draft (LLM unavailable)")
            draft_text = f"""Subject: Re: {subject}

Body:
(Fallback Draft - LLM unavailable)

Thank you for your email regarding "{subject}".

I have received your message and will review it. Please allow me some time to provide a proper response.

Best regards"""
        
        # Parse subject and body (simplified parsing)
        lines = draft_text.split('\n')
        original_subject = subject.replace('Re: ', '').replace('RE: ', '')
        draft_body = draft_text
        draft_subject = original_subject
        
        # Try to extract subject if present
        for i, line in enumerate(lines):
            if line.lower().startswith('subject:'):
                draft_subject = line.split(':', 1)[1].strip()
                draft_body = '\n'.join(lines[i+1:]).strip()
                break
        
        # Extract recipient email from sender
        recipient_email = email.get('from_email', '')
        if not recipient_email and sender:
            # Try to extract from sender field
            if '<' in sender:
                recipient_email = sender.split('<')[1].split('>')[0]
            else:
                recipient_email = sender
        
        # Create draft in database
        draft_data = {
            "id": str(uuid.uuid4()),
            "email_id": request.email_id,
            "subject": f"Re: {draft_subject}" if not draft_subject.startswith("Re:") else draft_subject,
            "body": draft_body,
            "to": [recipient_email] if recipient_email else [],
            "status": "draft"
        }
        
        result = db.table("drafts").insert(draft_data).execute()
        draft = result.data[0]
        
        return AgentGenerateDraftResponse(
            draft_id=draft["id"],
            subject=draft["subject"],
            body=draft["body"],
            to=draft["to"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating draft: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate draft: {str(e)}")

@router.post("/agent/query", response_model=AgentQueryResponse)
async def query_email(
    request: AgentQueryRequest,
    db: Optional[Client] = Depends(get_db),
    llm: Optional[GeminiClient] = Depends(get_llm)
):
    """
    Flexible query endpoint for email operations.
    
    Supports:
    - summarize: "Summarize this email"
    - urgent: "Show urgent emails" or "Is this urgent?"
    - tasks: "Extract tasks" or "What needs to be done?"
    - reply: "Generate a reply" or "Suggest a response"
    - custom: Any other query about the email
    """
    try:
        if not db:
            raise HTTPException(status_code=503, detail="Database not available")
        
        # Create agent service
        agent_service = AgentService(db=db, llm=llm)
        
        # Handle special cases: inbox-wide queries (no email_id needed)
        query_lower = request.query.lower().strip()
        
        # Check for category-based queries (show me all X emails)
        category_keywords = {
            "urgent": ["urgent", "high priority", "critical"],
            "important": ["important"],
            "spam": ["spam", "scam"],
            "newsletter": ["newsletter", "subscription"],
            "to-do": ["to-do", "todo", "action", "task"],
            "other": ["other"]
        }
        
        # Check if query is asking for emails by category
        detected_category = None
        for category, keywords in category_keywords.items():
            for keyword in keywords:
                if keyword in query_lower and any(phrase in query_lower for phrase in ["show", "list", "all", "find", "get", "display"]):
                    detected_category = category
                    break
            if detected_category:
                break
        
        if detected_category:
            # Get emails by category
            result = db.table("emails").select("*").order("timestamp", desc=True).execute()
            all_emails = result.data or []
            
            # Filter by category
            if detected_category == "urgent":
                # For urgent, check both category and keywords
                filtered_emails = []
                for email in all_emails:
                    email_category = email.get("category", "").lower()
                    subject_lower = email.get("subject", "").lower()
                    body_lower = email.get("body", "").lower()
                    
                    if email_category == "urgent" or any(kw in subject_lower or kw in body_lower for kw in ["urgent", "asap", "immediate", "critical"]):
                        filtered_emails.append(email)
            else:
                # For other categories, filter by category field
                filtered_emails = [e for e in all_emails if e.get("category", "").lower() == detected_category]
            
            if filtered_emails:
                response_text = f"Found {len(filtered_emails)} {detected_category} email(s):\n\n"
                for email in filtered_emails[:10]:  # Limit to 10
                    sender = email.get('sender', 'Unknown')
                    subject = email.get('subject', 'No subject')
                    timestamp = email.get('timestamp', '')
                    response_text += f"- **{subject}**\n  From: {sender}\n"
                    if timestamp:
                        response_text += f"  Date: {timestamp[:10]}\n"
                    response_text += "\n"
                
                if len(filtered_emails) > 10:
                    response_text += f"\n... and {len(filtered_emails) - 10} more."
            else:
                response_text = f"No {detected_category} emails found in your inbox."
            
            return AgentQueryResponse(
                email_id="all",
                query=request.query,
                response=response_text,
                operation_type="category_query"
            )
        
        # Process query for specific email
        if not request.email_id:
            # Try to handle general inbox queries
            if any(phrase in query_lower for phrase in ["all emails", "inbox", "list emails", "show emails"]):
                result = db.table("emails").select("*").order("timestamp", desc=True).limit(20).execute()
                all_emails = result.data or []
                
                if all_emails:
                    response_text = f"Found {len(all_emails)} email(s) in your inbox:\n\n"
                    for email in all_emails[:10]:
                        sender = email.get('sender', 'Unknown')
                        subject = email.get('subject', 'No subject')
                        category = email.get('category', 'uncategorized')
                        response_text += f"- **{subject}** ({category})\n  From: {sender}\n\n"
                    
                    if len(all_emails) > 10:
                        response_text += f"\n... and {len(all_emails) - 10} more."
                else:
                    response_text = "Your inbox is empty."
                
                return AgentQueryResponse(
                    email_id="all",
                    query=request.query,
                    response=response_text,
                    operation_type="inbox_query"
                )
            
            raise HTTPException(status_code=400, detail="email_id is required for this query, or ask about all emails/categories")
        
        result = await agent_service.process_query(request.email_id, request.query)
        
        return AgentQueryResponse(
            email_id=result["email_id"],
            query=result["query"],
            response=result["response"],
            operation_type=result["operation_type"]
        )
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"Value error in query: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to process query: {str(e)}")

