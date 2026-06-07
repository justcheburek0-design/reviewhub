"""Integration Pydantic schemas."""
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime

class IntegrationCreate(BaseModel):
    integration_type: str
    name: str
    config: Dict[str, Any]

class IntegrationUpdate(BaseModel):
    name: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

class IntegrationResponse(BaseModel):
    id: int
    organization_id: int
    integration_type: str
    name: str
    is_active: bool
    last_triggered: Optional[datetime]
    trigger_count: int
    error_count: int
    last_error: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class IntegrationTestRequest(BaseModel):
    integration_id: int
    test_payload: Optional[Dict[str, Any]] = None

class WebhookLogResponse(BaseModel):
    id: int
    integration_id: int
    event_type: str
    response_status: Optional[int]
    success: bool
    error_message: Optional[str]
    duration_ms: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True
