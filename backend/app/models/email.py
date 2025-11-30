from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr

class EmailModel(BaseModel):
    id: str
    from_email: str
    from_name: str
    to: List[str]
    subject: str
    body: str
    timestamp: datetime
    is_read: bool = False
    priority: Optional[str] = None
    category: Optional[str] = None

    class Config:
        from_attributes = True

