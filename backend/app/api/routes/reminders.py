from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.database.models import (
    DoseLog,
    Medication
)

from app.schemas.reminder import (
    DoseResponse
)

from app.services.reminder_service import (
    generate_dose_logs,
    calculate_adherence
)


router = APIRouter(
    prefix="/reminders",
    tags=["Reminders"]
)


# ============================================================
# GET ALL PENDING REMINDERS
# GET /reminders/
#
# This endpoint is used by the frontend:
# API.get("/reminders/")
# ============================================================

@router.get(
    "/",
    response_model=list[DoseResponse]
)
def get_all_reminders(
    db: Session = Depends(get_db)
):

    reminders = (
        db.query(DoseLog)
        .filter(
            DoseLog.status == "pending"
        )
        .order_by(
            DoseLog.scheduled_time.asc()
        )
        .all()
    )

    return reminders


# ============================================================
# GENERATE MEDICATION SCHEDULE
# POST /reminders/generate/{medication_id}
# ============================================================

@router.post(
    "/generate/{medication_id}"
)
def generate_schedule(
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

    try:

        logs = generate_dose_logs(
            db,
            medication_id
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    return {
        "message": "Medication schedule generated.",
        "medication_id": medication_id,
        "dose_logs_created": len(logs)
    }


# ============================================================
# GET TODAY'S REMINDERS FOR A MEDICATION
# GET /reminders/today/{medication_id}
# ============================================================

@router.get(
    "/today/{medication_id}",
    response_model=list[DoseResponse]
)
def get_today_reminders(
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

    today = datetime.now().date()

    doses = (
        db.query(DoseLog)
        .filter(
            DoseLog.medication_id == medication_id
        )
        .order_by(
            DoseLog.scheduled_time.asc()
        )
        .all()
    )

    return [
        dose
        for dose in doses
        if dose.scheduled_time
        and dose.scheduled_time.date() == today
    ]


# ============================================================
# GET ALL PENDING REMINDERS
# GET /reminders/pending
# ============================================================

@router.get(
    "/pending",
    response_model=list[DoseResponse]
)
def get_pending_reminders(
    db: Session = Depends(get_db)
):

    return (
        db.query(DoseLog)
        .filter(
            DoseLog.status == "pending"
        )
        .order_by(
            DoseLog.scheduled_time.asc()
        )
        .all()
    )


# ============================================================
# MARK DOSE AS TAKEN
# PATCH /reminders/{dose_id}/taken
# ============================================================

@router.patch(
    "/{dose_id}/taken"
)
def mark_dose_taken(
    dose_id: int,
    db: Session = Depends(get_db)
):

    dose = (
        db.query(DoseLog)
        .filter(
            DoseLog.id == dose_id
        )
        .first()
    )

    if not dose:

        raise HTTPException(
            status_code=404,
            detail="Dose not found."
        )

    dose.status = "taken"
    dose.actual_time = datetime.now()

    db.commit()
    db.refresh(dose)

    return {
        "message": "Dose marked as taken.",
        "dose_id": dose.id,
        "status": dose.status,
        "actual_time": dose.actual_time
    }


# ============================================================
# MARK DOSE AS SKIPPED
# PATCH /reminders/{dose_id}/skipped
# ============================================================

@router.patch(
    "/{dose_id}/skipped"
)
def mark_dose_skipped(
    dose_id: int,
    db: Session = Depends(get_db)
):

    dose = (
        db.query(DoseLog)
        .filter(
            DoseLog.id == dose_id
        )
        .first()
    )

    if not dose:

        raise HTTPException(
            status_code=404,
            detail="Dose not found."
        )

    dose.status = "skipped"
    dose.actual_time = datetime.now()

    db.commit()
    db.refresh(dose)

    return {
        "message": "Dose marked as skipped.",
        "dose_id": dose.id,
        "status": dose.status,
        "actual_time": dose.actual_time
    }


# ============================================================
# MEDICATION ADHERENCE
# GET /reminders/adherence/{medication_id}
# ============================================================

@router.get(
    "/adherence/{medication_id}"
)
def get_adherence(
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

    return calculate_adherence(
        db,
        medication_id
    )