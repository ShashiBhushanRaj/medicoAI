from typing import List, Optional

from pydantic import BaseModel, Field


class Medication(BaseModel):

    name: str = Field(
        description="Medicine name exactly as identified from the prescription"
    )

    strength: Optional[str] = Field(
        default=None,
        description="Medicine strength such as 500 mg"
    )

    dose: Optional[str] = Field(
        default=None,
        description="Amount taken per dose"
    )

    frequency: Optional[str] = Field(
        default=None,
        description="How frequently the medicine should be taken"
    )

    duration: Optional[str] = Field(
        default=None,
        description="Duration of treatment"
    )

    route: Optional[str] = Field(
        default=None,
        description="Route such as oral, topical, etc."
    )

    instructions: Optional[str] = Field(
        default=None,
        description="Additional instructions from the prescription"
    )


class MedicationExtraction(BaseModel):

    medications: List[Medication]