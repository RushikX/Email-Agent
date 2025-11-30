"""
Database models for email productivity agent
These represent the structure of data stored in Supabase
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

class Priority(str, Enum):
    """Email priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Category(str, Enum):
    """Email categories"""
    WORK = "work"
    PERSONAL = "personal"
    SPAM = "spam"
    NEWSLETTER = "newsletter"
    PROMOTION = "promotion"
    OTHER = "other"

class Sentiment(str, Enum):
    """Email sentiment"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"

class EmailModel:
    """Email database model"""
    def __init__(
        self,
        id: str,
        from_email: str,
        from_name: str,
        to: List[str],
        subject: str,
        body: str,
        timestamp: datetime,
        is_read: bool = False,
        priority: Optional[Priority] = None,
        category: Optional[Category] = None,
        sentiment: Optional[Sentiment] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.from_email = from_email
        self.from_name = from_name
        self.to = to
        self.subject = subject
        self.body = body
        self.timestamp = timestamp
        self.is_read = is_read
        self.priority = priority
        self.category = category
        self.sentiment = sentiment
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "from_email": self.from_email,
            "from_name": self.from_name,
            "to": self.to,
            "subject": self.subject,
            "body": self.body,
            "timestamp": self.timestamp.isoformat(),
            "is_read": self.is_read,
            "priority": self.priority.value if self.priority else None,
            "category": self.category.value if self.category else None,
            "sentiment": self.sentiment.value if self.sentiment else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'EmailModel':
        """Create model from dictionary"""
        return cls(
            id=data["id"],
            from_email=data["from_email"],
            from_name=data["from_name"],
            to=data["to"],
            subject=data["subject"],
            body=data["body"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            is_read=data.get("is_read", False),
            priority=Priority(data["priority"]) if data.get("priority") else None,
            category=Category(data["category"]) if data.get("category") else None,
            sentiment=Sentiment(data["sentiment"]) if data.get("sentiment") else None,
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else None,
            updated_at=datetime.fromisoformat(data["updated_at"]) if data.get("updated_at") else None
        )

class PromptModel:
    """Prompt template database model"""
    def __init__(
        self,
        id: str,
        name: str,
        template: str,
        description: Optional[str] = None,
        variables: Optional[List[str]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.name = name
        self.template = template
        self.description = description
        self.variables = variables or []
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "template": self.template,
            "description": self.description,
            "variables": self.variables,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PromptModel':
        """Create model from dictionary"""
        return cls(
            id=data["id"],
            name=data["name"],
            template=data["template"],
            description=data.get("description"),
            variables=data.get("variables", []),
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else None,
            updated_at=datetime.fromisoformat(data["updated_at"]) if data.get("updated_at") else None
        )
    
    def render(self, **kwargs) -> str:
        """Render template with provided variables"""
        rendered = self.template
        for key, value in kwargs.items():
            rendered = rendered.replace(f"{{{key}}}", str(value))
        return rendered

class DraftModel:
    """Email draft database model"""
    def __init__(
        self,
        id: str,
        email_id: str,
        subject: str,
        body: str,
        to: List[str],
        status: str = "draft",  # draft, pending, sent
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        sent_at: Optional[datetime] = None
    ):
        self.id = id
        self.email_id = email_id
        self.subject = subject
        self.body = body
        self.to = to
        self.status = status
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.sent_at = sent_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "email_id": self.email_id,
            "subject": self.subject,
            "body": self.body,
            "to": self.to,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "sent_at": self.sent_at.isoformat() if self.sent_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DraftModel':
        """Create model from dictionary"""
        return cls(
            id=data["id"],
            email_id=data["email_id"],
            subject=data["subject"],
            body=data["body"],
            to=data["to"],
            status=data.get("status", "draft"),
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else None,
            updated_at=datetime.fromisoformat(data["updated_at"]) if data.get("updated_at") else None,
            sent_at=datetime.fromisoformat(data["sent_at"]) if data.get("sent_at") else None
        )

