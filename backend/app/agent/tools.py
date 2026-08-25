from typing import Optional
from datetime import date
from langchain_core.tools import tool

from app.services.rag_service import (
    search_documents,
    generate_answer
)

from app.pharmacy.service import (
    search_medicine
)

from app.database.database import SessionLocal

from app.database.database import SessionLocal

from app.database.models import Medication

@tool
def pharmacy_search_tool(
    medicine_name: str,
    latitude: float,
    longitude: float,
    radius_km: float = 10
) -> str:
    """
    Search nearby pharmacies for availability
    of a medicine.

    Use this when the user asks where they can
    find a medicine nearby.
    """

    db = SessionLocal()

    try:

        results = search_medicine(

            db=db,

            medicine_name=medicine_name,

            latitude=latitude,

            longitude=longitude,

            radius_km=radius_km
        )


        if not results:

            return (
                f"No nearby pharmacy was found "
                f"with {medicine_name} in stock."
            )


        return str(results)

    finally:

        db.close()

@tool
def medical_rag_tool(
    question: str
) -> str:
    """
    Search the trusted medical knowledge base
    for general medical information.

    Use this for questions about medicines,
    medication concepts, adherence, and other
    information covered by the knowledge base.
    """

    results = search_documents(
        query=question,
        top_k=5
    )

    response = generate_answer(
        question=question,
        results=results
    )

    return response["answer"]


@tool
def medication_lookup_tool(
    medication_name: str
) -> str:
    """
    Look up medications currently stored
    in the user's medication database.
    """

    db = SessionLocal()

    try:

        medications = db.query(
            Medication
        ).filter(
            Medication.name.ilike(
                f"%{medication_name}%"
            )
        ).all()


        if not medications:

            return (
                f"No medication named "
                f"{medication_name} was found "
                f"in the user's medication list."
            )


        results = []

        for medication in medications:

            results.append({
                "name": medication.name,
                "strength": medication.strength,
                "dose": medication.dose,
                "frequency": medication.frequency,
                "duration": medication.duration,
                "start_date": (
                    str(medication.start_date)
                    if medication.start_date
                    else None
                ),
                "end_date": (
                    str(medication.end_date)
                    if medication.end_date
                    else None
                )
            })


        return str(results)

    finally:

        db.close()
        
        
@tool
def medication_status_tool(
    medication_name: str
) -> str:
    """
    Check the schedule and status of a medication.
    """

    db = SessionLocal()

    try:

        medication = db.query(
            Medication
        ).filter(
            Medication.name.ilike(
                f"%{medication_name}%"
            )
        ).first()


        if not medication:

            return (
                f"{medication_name} was not found "
                f"in the medication database."
            )


        today = date.today()


        if medication.start_date:

            if today < medication.start_date:

                status = "not started"

            elif (
                medication.end_date
                and today > medication.end_date
            ):

                status = "completed"

            else:

                status = "active"

        else:

            status = "schedule not configured"


        return str({
            "medicine": medication.name,
            "strength": medication.strength,
            "dose": medication.dose,
            "frequency": medication.frequency,
            "start_date": (
                str(medication.start_date)
                if medication.start_date
                else None
            ),
            "end_date": (
                str(medication.end_date)
                if medication.end_date
                else None
            ),
            "status": status
        })

    finally:

        db.close()
        

@tool
def safety_check_tool(
    question: str
) -> str:
    """
    Identify questions that should not be handled
    autonomously by the AI.
    """

    high_risk_patterns = [

        "stop taking",
        "stop my medicine",
        "increase dose",
        "decrease dose",
        "change dose",
        "double dose",
        "replace my medicine",
        "diagnose me",
        "what disease do i have",
        "emergency",
        "overdose",
        "allergic reaction"
    ]


    question_lower = question.lower()


    for pattern in high_risk_patterns:

        if pattern in question_lower:

            return (
                "SAFETY ESCALATION REQUIRED: "
                "This question involves a potentially "
                "high-risk medical decision. The AI agent "
                "must not independently make this decision. "
                "The user should consult a qualified "
                "healthcare professional."
            )


    return "No high-risk pattern detected."


TOOLS = [
    medical_rag_tool,
    medication_lookup_tool,
    medication_status_tool,
    safety_check_tool,
    pharmacy_search_tool
]