"""
Email ingestion service for processing inbox emails
"""
import json
import logging
import asyncio
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
try:
    from supabase import Client
except ImportError:
    Client = None
from app.llm import GeminiClient
from app.db import get_db

logger = logging.getLogger(__name__)

class IngestionService:
    """Service for ingesting emails from mock inbox and processing with LLM"""
    
    def __init__(self, db: Optional[Client] = None, llm: Optional[GeminiClient] = None):
        self.db = db
        self.llm = llm
        self.inbox_path = Path(__file__).parent.parent.parent.parent / "inbox" / "mock_inbox.json"
    
    async def load_mock_inbox(self) -> List[Dict[str, Any]]:
        """Load emails from mock inbox JSON file"""
        try:
            if not self.inbox_path.exists():
                logger.error(f"Mock inbox file not found at {self.inbox_path}")
                raise FileNotFoundError(f"Mock inbox file not found at {self.inbox_path}")
            
            with open(self.inbox_path, 'r', encoding='utf-8') as f:
                emails = json.load(f)
            
            logger.info(f"Loaded {len(emails)} emails from mock inbox")
            return emails
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse mock inbox JSON: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error loading mock inbox: {str(e)}")
            raise
    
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
    
    def extract_email_fields(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract required fields from email data"""
        try:
            # Extract sender (combine from_name and from_email)
            sender = f"{email_data.get('from_name', '')} <{email_data.get('from_email', '')}>".strip()
            if sender.startswith("<"):
                sender = email_data.get('from_email', '')
            
            # Parse timestamp
            timestamp_str = email_data.get('timestamp', '')
            try:
                if isinstance(timestamp_str, str):
                    # Handle ISO format
                    timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                else:
                    timestamp = datetime.fromisoformat(str(timestamp_str))
            except (ValueError, AttributeError):
                logger.warning(f"Invalid timestamp format: {timestamp_str}, using current time")
                timestamp = datetime.utcnow()
            
            return {
                "sender": sender,
                "subject": email_data.get('subject', ''),
                "timestamp": timestamp,
                "body": email_data.get('body', '')
            }
        except Exception as e:
            logger.error(f"Error extracting email fields: {str(e)}")
            raise
    
    async def categorize_email(self, email_data: Dict[str, Any], prompt_template: str) -> str:
        """Categorize email using LLM"""
        try:
            if not self.llm:
                logger.warning("LLM not available, returning default category")
                return "other"
            
            # Render prompt with email data
            prompt = prompt_template.format(
                from_name=email_data.get('from_name', 'Unknown'),
                from_email=email_data.get('from_email', ''),
                subject=email_data.get('subject', ''),
                body=email_data.get('body', '')
            )
            
            logger.debug(f"Categorizing email: {email_data.get('subject', 'No subject')}")
            category = await self.llm.generate_content(prompt, temperature=0.3)
            
            # Clean up category response (remove extra whitespace, newlines)
            category = category.strip().lower()
            
            # Validate category (support both old and new categories)
            valid_categories = ['important', 'newsletter', 'spam', 'to-do', 'work', 'personal', 'promotion', 'other']
            category_lower = category.lower()
            
            # Map old categories to new ones for backward compatibility
            category_mapping = {
                'work': 'important',
                'personal': 'important',
                'promotion': 'spam',
                'other': 'important'
            }
            
            if category_lower not in valid_categories:
                # Try to extract category from response
                for valid_cat in valid_categories:
                    if valid_cat in category_lower:
                        category = valid_cat
                        break
                else:
                    # Try mapping old categories
                    if category_lower in category_mapping:
                        category = category_mapping[category_lower]
                    else:
                        logger.warning(f"Invalid category '{category}', defaulting to 'important'")
                        category = "important"
            
            logger.info(f"Email categorized as: {category}")
            return category
        except Exception as e:
            logger.error(f"Error categorizing email: {str(e)}")
            return "other"
    
    async def extract_action_items(self, email_data: Dict[str, Any], prompt_template: str) -> List[str]:
        """Extract action items from email using LLM"""
        try:
            if not self.llm:
                logger.warning("LLM not available, returning empty action items")
                return []
            
            # Render prompt with email data
            prompt = prompt_template.format(
                from_name=email_data.get('from_name', 'Unknown'),
                from_email=email_data.get('from_email', ''),
                subject=email_data.get('subject', ''),
                body=email_data.get('body', '')
            )
            
            logger.debug(f"Extracting action items from: {email_data.get('subject', 'No subject')}")
            response = await self.llm.generate_content(prompt, temperature=0.3)
            
            # Parse action items from response
            action_items = []
            lines = response.split('\n')
            for line in lines:
                line = line.strip()
                # Skip empty lines and "No action items found"
                if not line or line.lower() == "no action items found":
                    continue
                # Extract bullet points
                if line.startswith('-') or line.startswith('*') or line.startswith('•'):
                    item = line.lstrip('-*• ').strip()
                    if item:
                        action_items.append(item)
                # Check for numbered items
                elif any(line.startswith(f"{i}.") for i in range(1, 10)):
                    item = line.split('.', 1)[1].strip() if '.' in line else line
                    if item:
                        action_items.append(item)
            
            # If no structured items found, check if response contains action items
            if not action_items and "no action items" not in response.lower():
                # Try to extract meaningful sentences
                sentences = [s.strip() for s in response.split('.') if s.strip()]
                if sentences:
                    action_items = sentences[:5]  # Limit to 5 items
            
            logger.info(f"Extracted {len(action_items)} action items")
            return action_items
        except Exception as e:
            logger.error(f"Error extracting action items: {str(e)}")
            return []
    
    async def load_email_basic(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """Load email with basic fields only, without categorization or action items"""
        try:
            logger.info(f"Loading email (basic): {email_data.get('subject', 'No subject')}")
            
            # Extract basic fields only
            extracted = self.extract_email_fields(email_data)
            
            # Combine all data without category or action items
            processed_email = {
                **extracted,
                "category": None,  # No category during initial load
                "action_items": [],  # No action items during initial load
                "draft": None  # No draft initially
            }
            
            logger.info(f"Successfully loaded email (basic): {extracted['subject']}")
            return processed_email
        except Exception as e:
            logger.error(f"Error loading email {email_data.get('id', 'unknown')}: {str(e)}")
            raise
    
    async def process_email(self, email_data: Dict[str, Any], prompts: Dict[str, str]) -> Dict[str, Any]:
        """Process a single email: extract fields, categorize, extract action items"""
        try:
            logger.info(f"Processing email: {email_data.get('subject', 'No subject')}")
            
            # Extract basic fields
            extracted = self.extract_email_fields(email_data)
            
            # Always use LLM categorization with prompts (ignore hardcoded categories from mock data)
            # This ensures that updated prompts affect email categorization
            category = await self.categorize_email(email_data, prompts['categorization'])
            logger.info(f"Email categorized using LLM prompt: {category}")
            
            # Extract action items
            action_items = await self.extract_action_items(email_data, prompts['action_item'])
            
            # Combine all data
            processed_email = {
                **extracted,
                "category": category,
                "action_items": action_items,
                "draft": None  # No draft initially
            }
            
            logger.info(f"Successfully processed email: {extracted['subject']}")
            return processed_email
        except Exception as e:
            logger.error(f"Error processing email {email_data.get('id', 'unknown')}: {str(e)}")
            raise
    
    async def store_email(self, email_data: Dict[str, Any], original_id: Optional[str] = None) -> Dict[str, Any]:
        """Store processed email in Supabase"""
        try:
            if not self.db:
                logger.error("Database not available, cannot store email")
                raise ValueError("Database not available")
            
            import uuid
            
            # Prepare data for Supabase
            # Convert timestamp to ISO format string
            timestamp_str = email_data["timestamp"]
            if isinstance(timestamp_str, datetime):
                timestamp_str = timestamp_str.isoformat()
            
            # Ensure action_items is a list (Supabase JSONB accepts Python lists directly)
            action_items = email_data.get("action_items", [])
            if not isinstance(action_items, list):
                action_items = []
            
            sender = email_data["sender"]
            subject = email_data["subject"]
            
            # Check if email already exists based on sender and subject
            # Using sender + subject is sufficient for mock data (they should be unique)
            # This prevents duplicates when loading mock inbox multiple times
            existing = self.db.table("emails").select("id").eq("sender", sender).eq("subject", subject).execute()
            
            # Handle category - use None if not provided or empty
            category = email_data.get("category")
            if category is None or category == "":
                category = None
            
            if existing.data and len(existing.data) > 0:
                # Email already exists, update it instead of creating duplicate
                existing_id = existing.data[0]["id"]
                logger.info(f"Email already exists (ID: {existing_id}), updating instead of creating duplicate")
                
                # Prepare update data (don't update the ID)
                # Only update category if it's provided (not None)
                update_data = {
                    "sender": sender,
                    "subject": subject,
                    "timestamp": timestamp_str,
                    "body": email_data["body"],
                    "action_items": action_items,
                    "draft": email_data.get("draft")
                }
                
                # Only include category in update if it's not None
                if category is not None:
                    update_data["category"] = category
                
                result = self.db.table("emails").update(update_data).eq("id", existing_id).execute()
                
                if not result.data:
                    raise ValueError("Failed to update existing email in database")
                
                logger.info(f"Successfully updated existing email: {subject}")
                return result.data[0]
            else:
                # Email doesn't exist, create new one
                # Generate a UUID for the email ID
                email_uuid = str(uuid.uuid4())
                
                db_data = {
                    "id": email_uuid,
                    "sender": sender,
                    "subject": subject,
                    "timestamp": timestamp_str,
                    "body": email_data["body"],
                    "action_items": action_items,
                    "draft": email_data.get("draft")
                }
                
                # Only include category if it's not None
                if category is not None:
                    db_data["category"] = category
                
                logger.info(f"Inserting new email: {db_data['subject']}")
                result = self.db.table("emails").insert(db_data).execute()
                
                if not result.data:
                    raise ValueError("Failed to store email in database")
                
                logger.info(f"Successfully stored new email: {db_data['subject']}")
                return result.data[0]
        except Exception as e:
            logger.error(f"Error storing email: {str(e)}")
            raise
    
    async def ingest_mock_inbox(self) -> Dict[str, Any]:
        """Main ingestion pipeline: load emails without categorization, store basic fields only"""
        try:
            if not self.db:
                raise ValueError("Database not available")
            
            logger.info("Starting inbox ingestion pipeline (basic load without categorization)")
            
            # Load emails from mock inbox
            emails = await self.load_mock_inbox()
            logger.info(f"Loaded {len(emails)} emails from mock inbox")
            
            # Process each email (basic load only, no categorization)
            processed_count = 0
            failed_count = 0
            results = []
            
            for index, email_data in enumerate(emails):
                try:
                    # Load email with basic fields only (no categorization, no action items)
                    processed_email = await self.load_email_basic(email_data)
                    
                    # Store in database
                    stored_email = await self.store_email(
                        processed_email,
                        original_id=email_data.get('id')
                    )
                    
                    processed_count += 1
                    results.append({
                        "id": stored_email.get("id"),
                        "subject": stored_email.get("subject"),
                        "status": "success"
                    })
                    
                    logger.info(f"Loaded and stored email {processed_count}/{len(emails)} (no categorization)")
                except Exception as e:
                    failed_count += 1
                    logger.error(f"Failed to load email {email_data.get('id', 'unknown')}: {str(e)}")
                    results.append({
                        "id": email_data.get('id', 'unknown'),
                        "subject": email_data.get('subject', 'Unknown'),
                        "status": "failed",
                        "error": str(e)
                    })
            
            summary = {
                "total": len(emails),
                "processed": processed_count,
                "failed": failed_count,
                "results": results
            }
            
            logger.info(f"Ingestion complete: {processed_count} loaded, {failed_count} failed (no categorization performed)")
            return summary
        except Exception as e:
            logger.error(f"Error in ingestion pipeline: {str(e)}")
            raise

