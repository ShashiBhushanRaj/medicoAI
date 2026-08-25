from sqlalchemy.orm import Session

from app.database.models import DoseLog


def calculate_adherence(
    db: Session,
    medication_id: int
):

    doses = db.query(
        DoseLog
    ).filter(
        DoseLog.medication_id
        == medication_id
    ).all()


    if not doses:

        return {
            "total_doses": 0,
            "taken": 0,
            "missed": 0,
            "skipped": 0,
            "pending": 0,
            "adherence_percentage": 0
        }


    taken = sum(
        1
        for dose in doses
        if dose.status == "taken"
    )


    missed = sum(
        1
        for dose in doses
        if dose.status == "missed"
    )


    skipped = sum(
        1
        for dose in doses
        if dose.status == "skipped"
    )


    pending = sum(
        1
        for dose in doses
        if dose.status == "pending"
    )


    completed_doses = (
        taken
        + missed
        + skipped
    )


    if completed_doses == 0:

        adherence = 0

    else:

        adherence = (
            taken
            / completed_doses
        ) * 100


    return {

        "total_doses": len(doses),

        "taken": taken,

        "missed": missed,

        "skipped": skipped,

        "pending": pending,

        "adherence_percentage": round(
            adherence,
            2
        )
    }
    
    