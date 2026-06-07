"""Export Pydantic schemas."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ExportRequest(BaseModel):
    format: str = "csv"  # csv, json, xlsx
    status: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    fields: Optional[list] = None

class ExportResponse(BaseModel):
    download_url: str
    expires_at: datetime
    file_size: int
    record_count: int
