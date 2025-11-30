import json
import os
from typing import List, Optional
from pathlib import Path
from app.schemas import EmailResponse, EmailAnalysis
from app.services.gemini_service import GeminiService

class EmailService:
    def __init__(self):
        self.inbox_path = Path(__file__).parent.parent.parent.parent / "inbox" / "mock_inbox.json"
        self.gemini_service = GeminiService()
    
    async def get_all_emails(self) -> List[EmailResponse]:
        """Load all emails from mock inbox"""
        try:
            with open(self.inbox_path, 'r', encoding='utf-8') as f:
                emails_data = json.load(f)
            
            emails = []
            for email_data in emails_data:
                email = EmailResponse(**email_data)
                emails.append(email)
            
            return sorted(emails, key=lambda x: x.timestamp, reverse=True)
        except FileNotFoundError:
            return []
        except Exception as e:
            raise Exception(f"Error loading emails: {str(e)}")
    
    async def get_email_by_id(self, email_id: str) -> Optional[EmailResponse]:
        """Get a specific email by ID"""
        emails = await self.get_all_emails()
        for email in emails:
            if email.id == email_id:
                return email
        return None
    
    async def analyze_email(self, email: EmailResponse) -> EmailAnalysis:
        """Analyze email using Gemini AI"""
        analysis = await self.gemini_service.analyze_email(email)
        return analysis

