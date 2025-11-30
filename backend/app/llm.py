import os
import logging
from typing import Optional, Dict, Any, List
import google.generativeai as genai
from google.generativeai.types import GenerateContentResponse

logger = logging.getLogger(__name__)

class GeminiClient:
    """Google Gemini LLM client wrapper with async support"""
    
    _instance: Optional['GeminiClient'] = None
    _model: Optional[Any] = None
    
    def __init__(self):
        """Initialize Gemini client with API key from environment"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is not set")
        
        genai.configure(api_key=api_key)
        # Use latest Gemini 2.0/2.5 models
        # Try in order: gemini-2.0-flash-exp (experimental), gemini-2.5-flash (stable), gemini-1.5-pro (fallback)
        # Note: Model availability depends on your API key and region
        model_names = [
              # Latest experimental (try first)
            'gemini-2.0-flash-lite',
            'gemini-2.5-flash',      # Latest stable (fast)
            'gemini-2.5-pro',        # Latest stable (capable)
            'gemini-1.5-pro',        # Previous generation
            'gemini-pro'             # Legacy fallback
        ]
        
        self.model = None
        self.model_name = None
        
        # Try to create model with first available name
        # The actual API call will happen on first use, so we just need to create the object
        for model_name in model_names:
            try:
                self.model = genai.GenerativeModel(model_name)
                self.model_name = model_name
                logger.info(f"Gemini client initialized with model: {model_name}")
                break
            except Exception as e:
                logger.debug(f"Could not create model {model_name}: {str(e)}")
                continue
        
        if self.model is None:
            # If all fail, use the first one anyway - error will be caught on first API call
            self.model = genai.GenerativeModel(model_names[0])
            self.model_name = model_names[0]
            logger.warning(f"Using model {model_names[0]} - availability will be tested on first API call")
    
    @classmethod
    async def get_instance(cls) -> 'GeminiClient':
        """Get or create Gemini client singleton instance"""
        if cls._instance is None:
            cls._instance = cls()
            # Test the model with a simple call to verify it works
            try:
                import asyncio
                test_response = await asyncio.to_thread(
                    cls._instance.model.generate_content,
                    "test"
                )
                logger.info(f"Model {cls._instance.model_name} test successful - LLM is available")
            except Exception as e:
                logger.error(f"Model {cls._instance.model_name} test failed: {str(e)}")
                logger.error("LLM will be unavailable - fallback responses will be used")
                # Set model to None so services know it's not available
                cls._instance.model = None
        return cls._instance
    
    async def generate_content(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate content using Gemini API
        
        Args:
            prompt: The input prompt
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens to generate (optional)
        
        Returns:
            Generated text content
        """
        if self.model is None:
            raise ValueError(f"Gemini model '{self.model_name}' is not available. Check your API key and model access.")
        
        try:
            generation_config = {
                "temperature": temperature,
            }
            if max_tokens:
                generation_config["max_output_tokens"] = max_tokens
            
            logger.debug(f"Calling Gemini API with model: {self.model_name}, prompt length: {len(prompt)}")
            
            # Use asyncio.to_thread to run the synchronous call in a thread pool
            import asyncio
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt,
                generation_config=generation_config
            )
            
            if not response.text:
                logger.warning("Gemini API returned empty response")
                raise ValueError("Empty response from Gemini API")
            
            logger.info(f"Gemini API success: generated {len(response.text)} characters")
            return response.text
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Gemini API error (model: {self.model_name}): {error_msg}")
            logger.error(f"Error type: {type(e).__name__}")
            # Re-raise with more context
            raise ValueError(f"Gemini API call failed with model '{self.model_name}': {error_msg}") from e
    
    async def generate_structured(
        self,
        prompt: str,
        response_format: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate structured content with JSON response
        
        Args:
            prompt: The input prompt
            response_format: Expected response format schema
        
        Returns:
            Parsed structured response
        """
        try:
            # Add JSON format instruction to prompt
            if response_format:
                format_instruction = f"\n\nPlease respond in JSON format with the following structure: {response_format}"
                prompt = prompt + format_instruction
            
            response_text = await self.generate_content(prompt, temperature=0.3)
            
            # In production, use proper JSON parsing
            # For now, return as dict with raw text
            return {
                "raw": response_text,
                "parsed": None  # Would contain parsed JSON in production
            }
        except Exception as e:
            logger.error(f"Structured generation error: {str(e)}")
            raise
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Chat completion with conversation history
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            system_prompt: Optional system prompt
        
        Returns:
            Assistant's response
        """
        try:
            # Build prompt from messages
            prompt_parts = []
            
            if system_prompt:
                prompt_parts.append(f"System: {system_prompt}\n\n")
            
            for message in messages:
                role = message.get("role", "user")
                content = message.get("content", "")
                prompt_parts.append(f"{role.capitalize()}: {content}\n")
            
            full_prompt = "".join(prompt_parts)
            response = await self.generate_content(full_prompt)
            return response
        except Exception as e:
            logger.error(f"Chat completion error: {str(e)}")
            raise

# Convenience function for dependency injection
async def get_llm() -> Optional[GeminiClient]:
    """Dependency function for FastAPI to get LLM client"""
    try:
        return await GeminiClient.get_instance()
    except ValueError:
        # API key not configured, return None
        logger.warning("Gemini API key not configured, returning None")
        return None
    except Exception as e:
        logger.error(f"Error getting LLM client: {str(e)}")
        return None

