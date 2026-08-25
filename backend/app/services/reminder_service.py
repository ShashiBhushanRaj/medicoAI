from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.database.models import DoseLog, Medication


# ============================================================
# GENERATE DOSE LOGS
# ============================================================

def generate_dose_logs(
    db: Session,
    medication_id: int
):
    medication = (
        db.query(Medication)
        .filter(
            Medication.id == medication_id
        )
        .first()
    )

    if not medication:
        raise ValueError(
            "Medication not found."
        )

    if not medication.start_date:
        raise ValueError(
            "Medication start date is missing."
        )

    if not medication.end_date:
        raise ValueError(
            "Medication end date is missing."
        )

    if not medication.doses_per_day:
        raise ValueError(
            "Doses per day is missing."
        )

    # Avoid generating duplicate dose logs
    existing_logs = (
        db.query(DoseLog)
        .filter(
            DoseLog.medication_id == medication_id
        )
        .count()
    )

    if existing_logs > 0:
        return (
            db.query(DoseLog)
            .filter(
                DoseLog.medication_id == medication_id
            )
            .all()
        )

    logs = []

    current_date = medication.start_date

    while current_date <= medication.end_date:

        doses_per_day = medication.doses_per_day

        # Generate equally spaced doses during the day
        if doses_per_day == 1:
            hours = [9]

        elif doses_per_day == 2:
            hours = [9, 21]

        elif doses_per_day == 3:
            hours = [8, 14, 20]

        elif doses_per_day == 4:
            hours = [8, 12, 16, 20]

        else:
            interval = 24 / doses_per_day

            hours = [
                int(8 + (interval * i))
                for i in range(doses_per_day)
            ]

        for hour in hours:

            scheduled_time = datetime(
                current_date.year,
                current_date.month,
                current_date.day,
                hour,
                0,
                0
            )

            dose_log = DoseLog(
                medication_id=medication_id,
                scheduled_time=scheduled_time,
                actual_time=None,
                status="pending"
            )

            db.add(dose_log)

            logs.append(dose_log)

        current_date += timedelta(days=1)

    db.commit()

    for log in logs:
        db.refresh(log)

    return logs


# ============================================================
# CALCULATE ADHERENCE
# ============================================================

def calculate_adherence(
    db: Session,
    medication_id: int
):
    doses = (
        db.query(DoseLog)
        .filter(
            DoseLog.medication_id == medication_id
        )
        .all()
    )

    taken = 0
    skipped = 0
    pending = 0

    for dose in doses:

        if dose.status == "taken":
            taken += 1

        elif dose.status == "skipped":
            skipped += 1

        else:
            pending += 1

    completed = taken + skipped

    if completed == 0:
        adherence_percentage = 0.0
    else:
        adherence_percentage = (
            taken / completed
        ) * 100

    return {
        "medication_id": medication_id,
        "total_doses": len(doses),
        "taken": taken,
        "skipped": skipped,
        "pending": pending,
        "adherence_percentage": round(
            adherence_percentage,
            2
        )
    }