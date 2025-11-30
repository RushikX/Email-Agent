import os
import asyncio
import google.generativeai as genai
from typing import List
from app.schemas import EmailResponse, EmailAnalysis

class GeminiService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is not set")
        
        genai.configure(api_key=api_key)
        # Use latest Gemini 2.0/2.5 models
        # Try in order: gemini-2.0-flash-exp (experimental), gemini-2.5-flash (stable), gemini-1.5-pro (fallback)
        model_names = [
            'gemini-2.0-flash-exp',  # Latest experimental (try first)
            'gemini-2.5-flash',      # Latest stable (fast)
            'gemini-2.5-pro',        # Latest stable (capable)
            'gemini-1.5-pro',        # Previous generation
            'gemini-pro'             # Legacy fallback
        ]
        
        self.model = None
        self.model_name = None
        
        # Try to create model with first available name
        for model_name in model_names:
            try:
                self.model = genai.GenerativeModel(model_name)
                self.model_name = model_name
                break
            except Exception:
                continue
        
        if self.model is None:
            # If all fail, use the first one anyway - error will be caught on first API call
            self.model = genai.GenerativeModel(model_names[0])
            self.model_name = model_names[0]
    
    async def analyze_email(self, email: EmailResponse) -> EmailAnalysis:
        """Analyze email content using Gemini AI"""
        prompt = f"""
        Analyze the following email and provide a structured analysis:
        
        From: {email.from_name} ({email.from_email})
        Subject: {email.subject}
        Body: {email.body}
        
        Please provide:
        1. A brief summary (2-3 sentences)
        2. Priority level (low, medium, high, urgent)
        3. Category (work, personal, spam, newsletter, etc.)
        4. Action items (list any tasks or follow-ups needed)
        5. Sentiment (positive, neutral, negative)
        6. Suggested response (optional, if a response seems appropriate)
        
        Format your response as JSON with these keys: summary, priority, category, action_items, sentiment, suggested_response
        """
        
        try:
            # Use asyncio.to_thread to run the synchronous call in a thread pool
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            # Parse the response (in a real implementation, you'd want more robust parsing)
            # For now, return a structured response
            analysis_text = response.text
            
            # Extract structured data (simplified - in production, use proper JSON parsing)
            return EmailAnalysis(
                email_id=email.id,
                summary=self._extract_summary(analysis_text),
                priority=self._extract_priority(analysis_text),
                category=self._extract_category(analysis_text),
                action_items=self._extract_action_items(analysis_text),
                sentiment=self._extract_sentiment(analysis_text),
                suggested_response=self._extract_suggested_response(analysis_text)
            )
        except Exception as e:
            # Fallback analysis if Gemini fails
            return EmailAnalysis(
                email_id=email.id,
                summary=f"Email from {email.from_name} regarding {email.subject}",
                priority="medium",
                category="work",
                action_items=[],
                sentiment="neutral",
                suggested_response=None
            )
    
    def _extract_summary(self, text: str) -> str:
        """Extract summary from Gemini response"""
        # Simplified extraction - in production, use proper parsing
        if "summary" in text.lower():
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if "summary" in line.lower():
                    if i + 1 < len(lines):
                        return lines[i + 1].strip()
        return "Email analysis completed"
    
    def _extract_priority(self, text: str) -> str:
        """Extract priority from Gemini response"""
        text_lower = text.lower()
        if "urgent" in text_lower:
            return "urgent"
        elif "high" in text_lower:
            return "high"
        elif "low" in text_lower:
            return "low"
        return "medium"
    
    def _extract_category(self, text: str) -> str:
        """Extract category from Gemini response"""
        text_lower = text.lower()
        categories = ["work", "personal", "spam", "newsletter", "promotion"]
        for category in categories:
            if category in text_lower:
                return category
        return "work"
    
    def _extract_action_items(self, text: str) -> List[str]:
        """Extract action items from Gemini response"""
        # Simplified extraction
        items = []
        if "action" in text.lower():
            lines = text.split('\n')
            for line in lines:
                if any(marker in line.lower() for marker in ['-', '*', '•', '1.', '2.', '3.']):
                    cleaned = line.strip().lstrip('-*•1234567890. ').strip()
                    if cleaned:
                        items.append(cleaned)
        return items[:5]  # Limit to 5 items
    
    def _extract_sentiment(self, text: str) -> str:
        """Extract sentiment from Gemini response"""
        text_lower = text.lower()
        if "positive" in text_lower:
            return "positive"
        elif "negative" in text_lower:
            return "negative"
        return "neutral"
    
    def _extract_suggested_response(self, text: str) -> str:
        """Extract suggested response from Gemini response"""
        if "suggested response" in text.lower() or "response:" in text.lower():
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if "response" in line.lower():
                    if i + 1 < len(lines):
                        return lines[i + 1].strip()
        return None

