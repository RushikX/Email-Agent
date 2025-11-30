"""
Agent service for flexible email queries and operations
"""
import logging
from typing import Dict, Any, Optional, List
try:
    from supabase import Client
except ImportError:
    Client = None
from app.llm import GeminiClient

logger = logging.getLogger(__name__)

class AgentService:
    """Service for handling flexible agent queries"""
    
    def __init__(self, db: Optional[Client] = None, llm: Optional[GeminiClient] = None):
        self.db = db
        self.llm = llm
    
    async def get_prompts(self) -> Dict[str, str]:
        """Get prompt templates from database"""
        try:
            if not self.db:
                logger.warning("Database not available, using default prompts")
                from app.utils.prompt_templates import get_default_prompts
                return get_default_prompts()
            
            result = self.db.table("prompts").select("*").order("timestamp", desc=True).limit(1).execute()
            
            if result.data:
                prompts = result.data[0]
                return {
                    "categorization": prompts.get("categorization", ""),
                    "action_item": prompts.get("action_item", ""),
                    "auto_reply": prompts.get("auto_reply", "")
                }
            else:
                logger.warning("No prompts found in database, using defaults")
                from app.utils.prompt_templates import get_default_prompts
                return get_default_prompts()
        except Exception as e:
            logger.warning(f"Error fetching prompts from database: {str(e)}, using defaults")
            from app.utils.prompt_templates import get_default_prompts
            return get_default_prompts()
    
    def detect_operation_type(self, query: str) -> str:
        """Detect the type of operation from the query"""
        query_lower = query.lower().strip()
        
        # Check for specific operations
        if any(keyword in query_lower for keyword in ["summarize", "summary", "brief", "overview"]):
            return "summarize"
        elif any(keyword in query_lower for keyword in ["urgent", "priority", "important", "critical"]):
            return "urgent"
        elif any(keyword in query_lower for keyword in ["task", "action", "todo", "extract", "what needs to be done"]):
            return "tasks"
        elif any(keyword in query_lower for keyword in ["reply", "respond", "answer", "draft", "suggest"]):
            return "reply"
        else:
            return "custom"
    
    def build_prompt(
        self,
        query: str,
        email_data: Dict[str, Any],
        prompts: Dict[str, str],
        operation_type: str
    ) -> str:
        """Build a combined prompt from query, email, and stored prompts"""
        # Extract email information
        sender = email_data.get("sender", "Unknown")
        subject = email_data.get("subject", "")
        body = email_data.get("body", "")
        category = email_data.get("category", "")
        action_items = email_data.get("action_items", [])
        
        # Build email context
        email_context = f"""Email Details:
From: {sender}
Subject: {subject}
Body: {body}"""
        
        if category:
            email_context += f"\nCategory: {category}"
        if action_items:
            email_context += f"\nExisting Action Items: {', '.join(action_items)}"
        
        # Build prompt based on operation type
        if operation_type == "summarize":
            base_prompt = prompts.get("categorization", "")
            # Use categorization prompt as base but modify for summary
            prompt = f"""You are an email assistant. {query}

{email_context}

Provide a concise summary (2-3 sentences) of this email, highlighting the key points and main purpose."""
        
        elif operation_type == "urgent":
            prompt = f"""You are an email assistant. {query}

{email_context}

Analyze this email and determine:
1. Is this email urgent or high priority?
2. Why or why not?
3. What makes it urgent (if applicable)?

Provide a clear assessment."""
        
        elif operation_type == "tasks":
            base_prompt = prompts.get("action_item", "")
            # Use action item prompt template
            if "{from_name}" in base_prompt:
                # Render the template
                from_name = sender.split("<")[0].strip() if "<" in sender else sender
                from_email = sender.split("<")[1].strip(">") if "<" in sender else ""
                base_prompt = base_prompt.format(
                    from_name=from_name,
                    from_email=from_email,
                    subject=subject,
                    body=body
                )
            prompt = f"""You are an email assistant. {query}

{email_context}

{base_prompt}

Extract all action items, tasks, or follow-up actions needed from this email."""
        
        elif operation_type == "reply":
            base_prompt = prompts.get("auto_reply", "")
            # Use auto reply prompt template
            if "{from_name}" in base_prompt:
                # Render the template
                from_name = sender.split("<")[0].strip() if "<" in sender else sender
                from_email = sender.split("<")[1].strip(">") if "<" in sender else ""
                base_prompt = base_prompt.format(
                    from_name=from_name,
                    from_email=from_email,
                    subject=subject,
                    body=body
                )
            prompt = f"""You are an email assistant. {query}

{email_context}

{base_prompt}

Generate an appropriate email response based on the user's specific request."""
        
        else:  # custom query
            # For custom queries, combine all relevant prompts
            categorization_prompt = prompts.get("categorization", "")
            action_item_prompt = prompts.get("action_item", "")
            auto_reply_prompt = prompts.get("auto_reply", "")
            
            # Build a flexible prompt that incorporates stored prompts
            prompt = f"""You are an email productivity assistant. The user has asked: "{query}"

{email_context}

You have access to the following analysis capabilities:
1. Categorization: {categorization_prompt[:100]}...
2. Action Item Extraction: {action_item_prompt[:100]}...
3. Reply Generation: {auto_reply_prompt[:100]}...

Based on the user's query, provide a helpful and relevant response. Use the email content and your analysis capabilities to answer the query comprehensively."""
        
        return prompt
    
    async def process_query(
        self,
        email_id: str,
        query: str
    ) -> Dict[str, Any]:
        """Process a flexible query about an email (with graceful fallback if LLM is unavailable)"""
        try:
            if not self.db:
                raise ValueError("Database not available")
            
            logger.info(f"Processing query for email {email_id}: {query}")
            
            # Fetch email from database
            result = self.db.table("emails").select("*").eq("id", email_id).execute()
            if not result.data:
                raise ValueError(f"Email {email_id} not found")
            
            email_data = result.data[0]
            logger.debug(f"Retrieved email: {email_data.get('subject', 'No subject')}")
            
            # Fetch prompts from database
            prompts = await self.get_prompts()
            logger.debug("Retrieved prompt templates")
            
            # Detect operation type
            operation_type = self.detect_operation_type(query)
            logger.info(f"Detected operation type: {operation_type}")
            
            # Build combined prompt
            prompt = self.build_prompt(query, email_data, prompts, operation_type)
            logger.debug(f"Built prompt (length: {len(prompt)} characters)")
            
            response: Optional[str] = None
            llm_error: Optional[str] = None
            
            # Try to use LLM if available
            if self.llm:
                try:
                    logger.info(f"Attempting LLM call for operation: {operation_type}")
                    response = await self.llm.generate_content(prompt, temperature=0.7)
                    logger.info(f"Generated response (length: {len(response)} characters)")
                except Exception as e:
                    llm_error = str(e)
                    logger.error(f"Error generating agent response with LLM, using fallback: {llm_error}")
                    logger.error(f"Error type: {type(e).__name__}")
                    logger.error(f"Full error details: {repr(e)}")
            
            # If no LLM response, build a simple heuristic fallback so the chat still works
            if not response:
                logger.info("Using fallback agent response (LLM unavailable or failed)")
                body = email_data.get("body", "")
                subject = email_data.get("subject", "")
                
                if operation_type == "summarize":
                    # Simple summary: first few sentences / lines
                    sentences = [s.strip() for s in body.split('.') if s.strip()]
                    summary = '. '.join(sentences[:2]) + ('.' if sentences else '')
                    response = f"(Fallback summary – LLM unavailable)\n\nSubject: {subject}\n\nSummary: {summary or 'No content to summarize.'}"
                
                elif operation_type == "urgent":
                    text = f"{subject}\n{body}".lower()
                    urgent_keywords = ["urgent", "asap", "immediate", "critical", "important", "high priority"]
                    is_urgent = any(k in text for k in urgent_keywords)
                    reason = "Found urgent keywords in the email." if is_urgent else "No obvious urgent keywords found."
                    response = f"(Fallback urgency check – LLM unavailable)\n\nIs this urgent? {'Yes' if is_urgent else 'Likely no'}.\nReason: {reason}"
                
                elif operation_type == "tasks":
                    # Heuristic: look for bullet-like lines
                    lines = body.splitlines()
                    tasks: List[str] = []
                    for line in lines:
                        stripped = line.strip()
                        if not stripped:
                            continue
                        if stripped[0] in "-*•" or any(stripped.lower().startswith(p) for p in ["please", "kindly", "could you", "can you"]):
                            tasks.append(stripped.lstrip("-*• ").strip())
                    response = "(Fallback task extraction – LLM unavailable)\n\n"
                    if tasks:
                        response += "Possible tasks identified:\n" + "\n".join(f"- {t}" for t in tasks)
                    else:
                        response += "No clear tasks were detected from the email text."
                
                elif operation_type == "reply":
                    sender = email_data.get("sender", "the sender")
                    response = (
                        "(Fallback reply guidance – LLM unavailable)\n\n"
                        f"You might reply along these lines to {sender}:\n\n"
                        f"1. Acknowledge their message about \"{subject}\".\n"
                        "2. Answer any explicit questions.\n"
                        "3. Confirm next steps or propose a time if they asked for a meeting.\n\n"
                        "Draft your own wording and tone based on this guidance."
                    )
                else:
                    # Custom query: generic explanation
                    response = (
                        "(Fallback response – LLM unavailable)\n\n"
                        "The AI model is currently unavailable, so I cannot generate a rich answer. "
                        "However, you can review the email subject and body directly and apply your query manually.\n\n"
                        f"Subject: {subject}\n\n"
                        f"Body:\n{body}"
                    )
            
            return {
                "email_id": email_id,
                "query": query,
                "response": response,
                "operation_type": operation_type
            }
        except ValueError as e:
            logger.error(f"Value error in process_query: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            raise
    
    async def get_urgent_emails(self) -> List[Dict[str, Any]]:
        """Get urgent emails from the database"""
        try:
            if not self.db:
                raise ValueError("Database not available")
            
            # Get all emails
            result = self.db.table("emails").select("*").order("timestamp", desc=True).execute()
            emails = result.data
            
            if not self.llm:
                # Fallback: return emails with urgent keywords
                urgent_keywords = ["urgent", "asap", "immediate", "critical", "important"]
                urgent_emails = []
                for email in emails:
                    subject_lower = email.get("subject", "").lower()
                    body_lower = email.get("body", "").lower()
                    if any(keyword in subject_lower or keyword in body_lower for keyword in urgent_keywords):
                        urgent_emails.append(email)
                return urgent_emails
            
            # Use LLM to determine urgency
            urgent_emails = []
            for email in emails[:20]:  # Limit to first 20 for performance
                try:
                    query_result = await self.process_query(email["id"], "Is this email urgent or high priority?")
                    response_lower = query_result["response"].lower()
                    if any(keyword in response_lower for keyword in ["yes", "urgent", "high priority", "critical", "important"]):
                        urgent_emails.append(email)
                except Exception as e:
                    logger.warning(f"Error checking urgency for email {email.get('id')}: {str(e)}")
                    continue
            
            return urgent_emails
        except Exception as e:
            logger.error(f"Error getting urgent emails: {str(e)}")
            raise

