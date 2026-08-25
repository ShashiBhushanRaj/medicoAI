from datetime import date
from typing import Optional

from pydantic import BaseModel


class MedicationCreate(BaseModel):

    prescription_id: int

    name: str

    strength: Optional[str] = None

    dose: Optional[str] = None

    frequency: Optional[str] = None

    duration: Optional[str] = None

    route: Optional[str] = None

    instructions: Optional[str] = None

    start_date: Optional[date] = None


class MedicationResponse(BaseModel):

    id: int

    prescription_id: int

    name: str

    strength: Optional[str]

    dose: Optional[str]

    frequency: Optional[str]

    duration: Optional[str]

    route: Optional[str]

    instructions: Optional[str]

    start_date: Optional[date]

    end_date: Optional[date]

    doses_per_day: Optional[int]

    total_doses: Optional[int]

    class Config:
        from_attributes = True