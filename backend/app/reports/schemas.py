from typing import Optional

from pydantic import BaseModel, Field


class MedicationData(BaseModel):

    name: Optional[str] = None

    strength: Optional[str] = None

    dose: Optional[str] = None

    frequency: Optional[str] = None

    duration: Optional[str] = None

    route: Optional[str] = None

    instructions: Optional[str] = None


class LabValue(BaseModel):

    test: Optional[str] = None

    value: Optional[str] = None

    unit: Optional[str] = None

    reference_range: Optional[str] = None


class MedicalReportData(BaseModel):

    report_type: Optional[str] = None

    report_date: Optional[str] = None

    patient_name: Optional[str] = None

    patient_age: Optional[int] = None

    patient_gender: Optional[str] = None

    findings: list[str] = Field(
        default_factory=list
    )

    diagnoses: list[str] = Field(
        default_factory=list
    )

    medications: list[MedicationData] = Field(
        default_factory=list
    )

    lab_values: list[LabValue] = Field(
        default_factory=list
    )

    recommendations: list[str] = Field(
        default_factory=list
    )