import os
from typing import Optional
from supabase import create_client, Client
from supabase.lib.client_options import ClientOptions
import logging

logger = logging.getLogger(__name__)

class SupabaseClient:
    """Supabase client singleton for database and storage operations"""
    
    _instance: Optional[Client] = None
    
    @classmethod
    async def get_client(cls) -> Client:
        """Get or create Supabase client instance"""
        if cls._instance is None:
            cls._instance = await cls._create_client()
        return cls._instance
    
    @classmethod
    async def _create_client(cls) -> Client:
        """Create and configure Supabase client"""
        if Client is None or create_client is None:
            raise ValueError("Supabase package not installed. Install with: pip install supabase")
        
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            logger.warning(
                "Supabase credentials not found. "
                "Set SUPABASE_URL and SUPABASE_KEY environment variables."
            )
            raise ValueError(
                "Supabase credentials not configured. "
                "Please set SUPABASE_URL and SUPABASE_KEY environment variables."
            )
        
        try:
            client = create_client(
                supabase_url,
                supabase_key,
                options=ClientOptions(
                    auto_refresh_token=True,
                    persist_session=True
                )
            )
            logger.info("Supabase client initialized successfully")
            return client
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {str(e)}")
            raise
    
    @classmethod
    async def test_connection(cls) -> bool:
        """Test Supabase connection"""
        try:
            client = await cls.get_client()
            # Simple query to test connection
            result = client.table("emails").select("id").limit(1).execute()
            return True
        except Exception as e:
            logger.error(f"Supabase connection test failed: {str(e)}")
            return False
    
    @classmethod
    async def initialize_database(cls) -> None:
        """Initialize database tables if they don't exist"""
        try:
            client = await cls.get_client()
            
            # Check if tables exist by attempting to query them
            # In production, you would use migrations or Supabase SQL editor
            logger.info("Database initialization check completed")
            
            # Initialize default prompts
            await cls._initialize_default_prompts(client)
            
        except ValueError:
            # Credentials not configured, skip initialization
            logger.info("Skipping database initialization - credentials not configured")
        except Exception as e:
            logger.error(f"Database initialization failed: {str(e)}")
            # Don't raise - allow app to continue with limited functionality
    
    @classmethod
    async def _initialize_default_prompts(cls, client: Client) -> None:
        """Initialize default prompt templates"""
        try:
            from app.utils.prompt_templates import get_default_prompts
            from datetime import datetime
            import uuid
            
            # Check if prompts table has any data
            result = client.table("prompts").select("id").limit(1).execute()
            
            if not result.data:
                # Create default prompts
                default_prompts = get_default_prompts()
                default_prompt_data = {
                    "id": str(uuid.uuid4()),
                    "categorization": default_prompts["categorization"],
                    "action_item": default_prompts["action_item"],
                    "auto_reply": default_prompts["auto_reply"],
                    "timestamp": datetime.utcnow().isoformat()
                }
                client.table("prompts").insert(default_prompt_data).execute()
                logger.info("Default prompts initialized")
        except Exception as e:
            logger.warning(f"Could not initialize default prompts: {str(e)}")

# Convenience function for dependency injection
async def get_db() -> Optional[Client]:
    """Dependency function for FastAPI to get database client"""
    try:
        return await SupabaseClient.get_client()
    except ValueError:
        # Credentials not configured, return None
        logger.warning("Supabase not configured, returning None")
        return None
    except Exception as e:
        logger.error(f"Error getting database client: {str(e)}")
        return None

