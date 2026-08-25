from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.services.adherence_service import (
    calculate_adherence
)

class DoseResponse(BaseModel):

    id: int

    medication_id: int

    scheduled_time: datetime

    actual_time: Optional[datetime] = None

    status: str

    class Config:
        from_attributes = True


class DoseAction(BaseModel):

    status: str
    
    
