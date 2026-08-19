from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class VerificationRequest(BaseModel):
    uid: str
    objective_id: str
    image_url: HttpUrl
    category: str
    duration_type: str


class ObjectiveCreate(BaseModel):
    title: str
    category: str
    duration_type: str  # "Daily" | "Weekly" | "Monthly"
    due_date: datetime


class ObjectiveUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None  # "Pending" | "Completed" | "Failed"
    due_date: Optional[datetime] = None