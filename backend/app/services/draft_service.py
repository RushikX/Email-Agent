"""
Draft generation service for email drafts
"""
import logging
from typing import Dict, Any, Optional, List
try:
    from supabase import Client
except ImportError:
    Client = None
from app.llm import GeminiClient

logger = logging.getLogger(__name__)

class DraftService:
    """Service for generating and managing email drafts"""
    
    def __init__(self, db: Optional[Client] = None, llm: Optional[GeminiClient] = None):
        self.db = db
        self.llm = llm
    
    async def get_auto_reply_prompt(self) -> str:
        """Get auto-reply prompt template from database"""
        try:
            if not self.db:
                logger.warning("Database not available, using default prompt")
                from app.utils.prompt_templates import DEFAULT_AUTO_REPLY_PROMPT
                return DEFAULT_AUTO_REPLY_PROMPT
            
            result = self.db.table("prompts").select("*").order("timestamp", desc=True).limit(1).execute()
            
            if result.data:
                prompts = result.data[0]
                return prompts.get("auto_reply", "")
            else:
                logger.warning("No prompts found in database, using default")
                from app.utils.prompt_templates import DEFAULT_AUTO_REPLY_PROMPT
                return DEFAULT_AUTO_REPLY_PROMPT
        except Exception as e:
            logger.warning(f"Error fetching prompt from database: {str(e)}, using default")
            from app.utils.prompt_templates import DEFAULT_AUTO_REPLY_PROMPT
            return DEFAULT_AUTO_REPLY_PROMPT
    
    async def get_email_context(self, email_id: str) -> Dict[str, Any]:
        """Get email context for draft generation"""
        try:
            if not self.db:
                raise ValueError("Database not available")
            
            result = self.db.table("emails").select("*").eq("id", email_id).execute()
            if not result.data:
                raise ValueError(f"Email {email_id} not found")
            
            email = result.data[0]
            return {
                "sender": email.get("sender", "Unknown"),
                "subject": email.get("subject", ""),
                "body": email.get("body", ""),
                "category": email.get("category", ""),
                "action_items": email.get("action_items", [])
            }
        except Exception as e:
            logger.error(f"Error getting email context: {str(e)}")
            raise
    
    def build_draft_prompt(
        self,
        email_context: Dict[str, Any],
        auto_reply_prompt: str,
        tone: str
    ) -> str:
        """Build LLM prompt for draft generation"""
        sender = email_context["sender"]
        subject = email_context["subject"]
        body = email_context["body"]
        category = email_context.get("category", "")
        action_items = email_context.get("action_items", [])
        
        # Extract sender name and email
        from_name = sender.split("<")[0].strip() if "<" in sender else sender
        from_email = sender.split("<")[1].strip(">") if "<" in sender else sender
        
        # Render auto-reply prompt template
        base_prompt = auto_reply_prompt
        if "{from_name}" in base_prompt:
            base_prompt = base_prompt.format(
                from_name=from_name,
                from_email=from_email,
                subject=subject,
                body=body
            )
        
        # Tone instructions
        tone_instructions = {
            "polite": "Use a polite, respectful, and courteous tone",
            "professional": "Use a professional, formal, and business-appropriate tone",
            "casual": "Use a casual, relaxed, and friendly tone",
            "friendly": "Use a warm, friendly, and approachable tone"
        }
        tone_instruction = tone_instructions.get(tone.lower(), tone_instructions["polite"])
        
        # Build comprehensive prompt
        prompt = f"""You are an email assistant. Generate a professional email response.

Original Email:
From: {sender}
Subject: {subject}
Body: {body}
"""
        
        if category:
            prompt += f"Category: {category}\n"
        if action_items:
            prompt += f"Action Items from Original: {', '.join(action_items)}\n"
        
        prompt += f"""
Requirements:
- {tone_instruction}
- Address all key points from the original email
- Be concise but complete (2-3 paragraphs)
- Include a proper greeting and closing
- Generate a subject line (prefixed with "Re: " if appropriate)

{base_prompt}

Provide your response in this exact format:
Subject: [subject line]
Body: [email body text]
Followups: [list any follow-up questions or items, one per line, or "None" if none]

IMPORTANT: This is a DRAFT ONLY. Do not send the email. The user will review and send it manually."""
        
        return prompt
    
    async def generate_draft(
        self,
        email_id: str,
        tone: str = "polite"
    ) -> Dict[str, Any]:
        """Generate an email draft using LLM (with graceful fallback)"""
        try:
            logger.info(f"Generating draft for email {email_id} with tone: {tone}")
            
            # Get email context
            email_context = await self.get_email_context(email_id)
            logger.debug(f"Retrieved email context: {email_context.get('subject', 'No subject')}")
            
            # Get auto-reply prompt
            auto_reply_prompt = await self.get_auto_reply_prompt()
            logger.debug("Retrieved auto-reply prompt template")
            
            # Build combined prompt
            prompt = self.build_draft_prompt(email_context, auto_reply_prompt, tone)
            logger.debug(f"Built draft prompt (length: {len(prompt)} characters)")
            
            # If LLM is not available, or if it fails, fall back to a simple draft
            response = None
            llm_error: Optional[str] = None
            if not self.llm:
                logger.warning("LLM service not available, using fallback draft generation")
            else:
                try:
                    # Generate draft using LLM
                    response = await self.llm.generate_content(prompt, temperature=0.7)
                    logger.info(f"Generated draft response (length: {len(response)} characters)")
                except Exception as e:
                    llm_error = str(e)
                    logger.error(f"Error generating draft with LLM, using fallback: {llm_error}")
            
            # If we didn't get a response from the LLM, construct a simple but usable draft
            if not response:
                original_subject = email_context.get("subject", "")
                original_body = email_context.get("body", "")
                sender = email_context.get("sender", "the sender")
                
                draft_subject = f"Re: {original_subject}" if original_subject else "Re: Your email"
                draft_body = (
                    f"Hi,\n\n"
                    f"This is a draft reply generated without AI because the LLM service is currently "
                    f"unavailable. Please review and edit before sending.\n\n"
                    f"Original message from {sender}:\n"
                    f"{original_body}\n\n"
                    f"Best regards,\n"
                    f"[Your Name]"
                )
                followups: List[str] = []
                
                metadata = {
                    "tone": tone,
                    "original_subject": original_subject,
                    "original_sender": sender,
                    "category": email_context.get("category", ""),
                    "action_items_addressed": len(email_context.get("action_items", [])) > 0,
                    "llm_fallback": True,
                    "llm_error": llm_error,
                }
                
                logger.info(f"Generated fallback draft for email {email_id}")
                return {
                    "subject": draft_subject,
                    "body": draft_body,
                    "followups": followups,
                    "metadata": metadata,
                }
            
            # Parse response
            draft_subject = ""
            draft_body = ""
            followups = []
            
            lines = response.split('\n')
            current_section = None
            
            for line in lines:
                line_lower = line.lower().strip()
                if line_lower.startswith('subject:'):
                    draft_subject = line.split(':', 1)[1].strip() if ':' in line else line
                    current_section = 'subject'
                elif line_lower.startswith('body:'):
                    current_section = 'body'
                    # Body starts after this line
                elif line_lower.startswith('followups:') or line_lower.startswith('follow-up:') or line_lower.startswith('follow-up'):
                    current_section = 'followups'
                elif current_section == 'body':
                    draft_body += line + '\n'
                elif current_section == 'followups':
                    if line.strip() and line.strip().lower() != 'none':
                        followups.append(line.strip())
            
            # Clean up
            draft_body = draft_body.strip()
            draft_subject = draft_subject.strip()
            
            # If subject is empty, generate one
            if not draft_subject:
                original_subject = email_context.get("subject", "")
                draft_subject = f"Re: {original_subject}" if not original_subject.startswith("Re:") else original_subject
            
            # If body is empty, use the full response
            if not draft_body:
                draft_body = response.strip()
            
            # Build metadata
            metadata = {
                "tone": tone,
                "original_subject": email_context.get("subject", ""),
                "original_sender": email_context.get("sender", ""),
                "category": email_context.get("category", ""),
                "generated_at": email_context.get("timestamp", ""),
                "action_items_addressed": len(email_context.get("action_items", [])) > 0
            }
            
            logger.info(f"Successfully generated draft: {draft_subject}")
            
            return {
                "subject": draft_subject,
                "body": draft_body,
                "followups": followups,
                "metadata": metadata
            }
        except ValueError as e:
            logger.error(f"Value error in generate_draft: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error generating draft: {str(e)}")
            raise

