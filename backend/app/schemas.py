"""
Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr, Field

# Email Schemas
class EmailBase(BaseModel):
    sender: str
    subject: str
    timestamp: datetime
    body: str
    category: Optional[str] = None
    action_items: Optional[List[str]] = None
    draft: Optional[str] = None

class EmailCreate(EmailBase):
    pass

class EmailUpdate(BaseModel):
    category: Optional[str] = None
    action_items: Optional[List[str]] = None
    draft: Optional[str] = None

class EmailResponse(EmailBase):
    id: str
    
    class Config:
        from_attributes = True

# Legacy schema for backward compatibility (if needed)
class EmailLegacyResponse(BaseModel):
    id: str
    from_email: str
    from_name: str
    to: List[str]
    subject: str
    body: str
    timestamp: datetime
    is_read: bool
    priority: Optional[str] = None
    category: Optional[str] = None
    
    class Config:
        from_attributes = True

class EmailAnalysis(BaseModel):
    email_id: str
    summary: str
    priority: str
    category: str
    action_items: List[str]
    sentiment: str
    suggested_response: Optional[str] = None

# Prompt Schemas
class PromptBase(BaseModel):
    categorization: str
    action_item: str
    auto_reply: str

class PromptCreate(PromptBase):
    pass

class PromptUpdate(BaseModel):
    categorization: Optional[str] = None
    action_item: Optional[str] = None
    auto_reply: Optional[str] = None

class PromptResponse(PromptBase):
    id: str
    timestamp: datetime
    
    class Config:
        from_attributes = True

# Draft Schemas
class DraftBase(BaseModel):
    email_id: str
    subject: str
    body: str
    metadata: Optional[Dict[str, Any]] = None

class DraftCreate(DraftBase):
    pass

class DraftUpdate(BaseModel):
    subject: Optional[str] = None
    body: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    status: Optional[str] = None

class DraftResponse(DraftBase):
    id: str
    status: str = "draft"
    created_at: datetime
    
    class Config:
        from_attributes = True

class DraftGenerateRequest(BaseModel):
    email_id: str
    tone: Optional[str] = "polite"  # polite, professional, casual, friendly

class DraftGenerateResponse(BaseModel):
    subject: str
    body: str
    followups: List[str] = []
    metadata: Dict[str, Any] = {}

class DraftSaveRequest(BaseModel):
    email_id: str
    subject: str
    body: str
    metadata: Optional[Dict[str, Any]] = None

# Agent Schemas
class AgentAnalyzeRequest(BaseModel):
    email_id: str
    analysis_type: Optional[str] = "full"  # full, summary, priority, sentiment

class AgentAnalyzeResponse(BaseModel):
    email_id: str
    analysis: Dict[str, Any]
    analysis_type: str

class AgentGenerateDraftRequest(BaseModel):
    email_id: str
    tone: Optional[str] = "professional"  # professional, casual, friendly
    length: Optional[str] = "medium"  # short, medium, long

class AgentGenerateDraftResponse(BaseModel):
    draft_id: str
    subject: str
    body: str
    to: List[str]

class AgentQueryRequest(BaseModel):
    email_id: Optional[str] = None
    query: str

class AgentQueryResponse(BaseModel):
    email_id: str
    query: str
    response: str
    operation_type: Optional[str] = None  # summarize, urgent, tasks, reply, custom

# Health Check Schema
class HealthResponse(BaseModel):
    status: str
    service: str
    database: Optional[str] = None
    llm: Optional[str] = None

# Analytics Schemas
class EmailAnalyticsResponse(BaseModel):
    total_emails: int
    emails_by_category: Dict[str, int]
    emails_by_priority: Dict[str, int]
    emails_with_action_items: int
    emails_with_drafts: int
    recent_emails_count: int  # Last 7 days
    top_senders: List[Dict[str, Any]]
    category_distribution: Dict[str, float]  # Percentage
    average_action_items_per_email: float

class BulkActionRequest(BaseModel):
    email_ids: List[str]
    action: str  # mark_read, mark_unread, delete, categorize, archive

class BulkActionResponse(BaseModel):
    success: bool
    processed_count: int
    failed_count: int
    message: str

class PriorityScoreRequest(BaseModel):
    email_id: str

class PriorityScoreResponse(BaseModel):
    email_id: str
    priority_score: float  # 0-100
    factors: Dict[str, Any]
    priority_level: str  # low, medium, high, urgent

