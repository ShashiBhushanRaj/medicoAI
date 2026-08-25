from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Medication, Prescription
from app.schemas.medication import (
    MedicationCreate,
    MedicationResponse
)
from app.services.medication_service import calculate_schedule


router = APIRouter(
    prefix="/medications",
    tags=["Medications"]
)


# ============================================================
# CREATE MEDICATION
# POST /medications/
# ============================================================

@router.post(
    "/",
    response_model=MedicationResponse
)
def create_medication(
    medication_data: MedicationCreate,
    db: Session = Depends(get_db)
):

    # Find prescription
    prescription = (
        db.query(Prescription)
        .filter(
            Prescription.id == medication_data.prescription_id
        )
        .first()
    )

    if not prescription:
        raise HTTPException(
            status_code=404,
            detail="Prescription not found."
        )

    # Calculate schedule
    schedule = calculate_schedule(
        frequency=medication_data.frequency,
        duration=medication_data.duration,
        start_date=medication_data.start_date
    )

    # Create medication
    medication = Medication(
        prescription_id=medication_data.prescription_id,

        # Medication belongs to same user as prescription
        user_id=prescription.user_id,

        name=medication_data.name,
        strength=medication_data.strength,
        dose=medication_data.dose,
        frequency=medication_data.frequency,
        duration=medication_data.duration,
        route=medication_data.route,
        instructions=medication_data.instructions,

        start_date=schedule["start_date"],
        end_date=schedule["end_date"],
        doses_per_day=schedule["doses_per_day"],
        total_doses=schedule["total_doses"]
    )

    db.add(medication)

    db.commit()

    db.refresh(medication)

    return medication


# ============================================================
# GET ALL MEDICATIONS
# GET /medications/
# ============================================================

@router.get(
    "/",
    response_model=list[MedicationResponse]
)
def get_all_medications(
    db: Session = Depends(get_db)
):

    medications = (
        db.query(Medication)
        .order_by(
            Medication.created_at.desc()
        )
        .all()
    )

    return medications


# ============================================================
# GET MEDICATIONS FOR PRESCRIPTION
# GET /medications/prescription/{prescription_id}
# ============================================================

@router.get(
    "/prescription/{prescription_id}",
    response_model=list[MedicationResponse]
)
def get_prescription_medications(
    prescription_id: int,
    db: Session = Depends(get_db)
):

    medications = (
        db.query(Medication)
        .filter(
            Medication.prescription_id == prescription_id
        )
        .order_by(
            Medication.created_at.desc()
        )
        .all()
    )

    return medications


# ============================================================
# GET SINGLE MEDICATION
# GET /medications/{medication_id}
# ============================================================

@router.get(
    "/{medication_id}",
    response_model=MedicationResponse
)
def get_medication(
    medication_id: int,
    db: Session = Depends(get_db)
):

    medication = (
        db.query(Medication)
        .filter(
            Medication.id == medication_id
        )
        .first()
    )

    if not medication:
        raise HTTPException(
            status_code=404,
            detail="Medication not found."
        )

    return medication