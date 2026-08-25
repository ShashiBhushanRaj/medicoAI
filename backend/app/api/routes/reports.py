import os
import uuid
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends,
)

from sqlalchemy.orm import Session

from app.database.database import get_db

from app.database.models import (
    User,
    Prescription,
    Medication,
)

from app.reports.extractor import (
    extract_report_text
)

from app.reports.service import (
    extract_medical_information
)

from app.services.medication_service import (
    calculate_schedule
)

from app.auth.dependencies import (
    get_current_user
)


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/reports",
    tags=["Medical Reports"]
)


# ============================================================
# UPLOAD DIRECTORY
# ============================================================

UPLOAD_DIR = os.path.join(
    "data",
    "reports"
)

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


# ============================================================
# ALLOWED FILE TYPES
# ============================================================

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp"
}


# ============================================================
# HELPER
# ============================================================

def get_medication_field(
    medication,
    field_name
):
    """
    Safely get a field from either:
    - Pydantic model
    - dictionary
    """

    # Pydantic model
    if hasattr(
        medication,
        field_name
    ):
        return getattr(
            medication,
            field_name,
            None
        )

    # Dictionary
    if isinstance(
        medication,
        dict
    ):
        return medication.get(
            field_name
        )

    return None


# ============================================================
# UPLOAD MEDICAL REPORT
# POST /reports/upload
# ============================================================

@router.post(
    "/upload"
)
async def upload_report(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user
    )
):
    """
    Complete medical report pipeline:

    1. Authenticate user
    2. Validate file
    3. Save report
    4. Extract text
    5. Extract structured medical information
    6. Create prescription
    7. Extract medications
    8. Create medication records
    9. Calculate medication schedules
    10. Commit everything
    """

    file_path = None

    try:

        # ====================================================
        # 1. AUTHENTICATION
        # ====================================================

        if not current_user:

            raise HTTPException(
                status_code=401,
                detail="Authentication required."
            )


        # ====================================================
        # 2. VALIDATE FILE
        # ====================================================

        if not file.filename:

            raise HTTPException(
                status_code=400,
                detail="No file selected."
            )


        extension = os.path.splitext(
            file.filename
        )[1].lower()


        if extension not in ALLOWED_EXTENSIONS:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Unsupported file type. "
                    "Please upload PDF, PNG, JPG, "
                    "JPEG or WEBP."
                )
            )


        # ====================================================
        # 3. CREATE UNIQUE FILE NAME
        # ====================================================

        unique_filename = (
            f"{uuid.uuid4()}{extension}"
        )


        file_path = os.path.join(
            UPLOAD_DIR,
            unique_filename
        )


        # ====================================================
        # 4. READ FILE
        # ====================================================

        contents = await file.read()


        if not contents:

            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )


        # ====================================================
        # 5. SAVE FILE
        # ====================================================

        with open(
            file_path,
            "wb"
        ) as output_file:

            output_file.write(
                contents
            )


        # ====================================================
        # 6. EXTRACT TEXT
        # ====================================================

        extracted_text = extract_report_text(
            file_path
        )


        if not extracted_text:

            raise HTTPException(
                status_code=422,
                detail=(
                    "Could not extract text "
                    "from the uploaded report."
                )
            )


        extracted_text = extracted_text.strip()


        if not extracted_text:

            raise HTTPException(
                status_code=422,
                detail=(
                    "The uploaded report does not "
                    "contain readable text."
                )
            )


        # ====================================================
        # 7. GEMINI STRUCTURED EXTRACTION
        # ====================================================

        structured_data = (
            extract_medical_information(
                extracted_text
            )
        )


        # ====================================================
        # DEBUG
        # ====================================================

        print(
            "\n=============================="
        )

        print(
            "EXTRACTED MEDICAL INFORMATION"
        )

        print(
            "=============================="
        )

        print(
            structured_data.model_dump()
        )

        print(
            "==============================\n"
        )


        # ====================================================
        # 8. CREATE PRESCRIPTION
        # ====================================================

        prescription = Prescription(

            user_id=current_user.id,

            original_filename=file.filename,

            stored_filename=unique_filename,

            extracted_text=extracted_text,

            uploaded_at=datetime.now(
                timezone.utc
            )
        )


        db.add(
            prescription
        )


        # We need the prescription ID
        db.flush()


        # ====================================================
        # 9. GET MEDICATIONS
        # ====================================================

        medications_data = (
            structured_data.medications
            or []
        )


        created_medications = []


        # ====================================================
        # 10. CREATE MEDICATION RECORDS
        # ====================================================

        for med_data in medications_data:

            # ------------------------------------------------
            # Extract fields individually
            # ------------------------------------------------

            name = get_medication_field(
                med_data,
                "name"
            )

            strength = get_medication_field(
                med_data,
                "strength"
            )

            dose = get_medication_field(
                med_data,
                "dose"
            )

            frequency = get_medication_field(
                med_data,
                "frequency"
            )

            duration = get_medication_field(
                med_data,
                "duration"
            )

            route = get_medication_field(
                med_data,
                "route"
            )

            instructions = get_medication_field(
                med_data,
                "instructions"
            )


            # ------------------------------------------------
            # Ignore empty medication
            # ------------------------------------------------

            if not name:

                continue


            # =================================================
            # DEBUG EACH MEDICATION
            # =================================================

            print(
                "\nMEDICATION FOUND:"
            )

            print(
                "Name:",
                name
            )

            print(
                "Strength:",
                strength
            )

            print(
                "Dose:",
                dose
            )

            print(
                "Frequency:",
                frequency
            )

            print(
                "Duration:",
                duration
            )

            print(
                "Route:",
                route
            )

            print(
                "Instructions:",
                instructions
            )


            # =================================================
            # 11. CALCULATE SCHEDULE
            # =================================================

            schedule = {
                "start_date": None,
                "end_date": None,
                "doses_per_day": None,
                "total_doses": None
            }


            try:

                schedule = calculate_schedule(

                    frequency=frequency,

                    duration=duration,

                    start_date=None

                )

            except Exception as e:

                print(
                    "Schedule calculation failed:",
                    str(e)
                )


            # =================================================
            # 12. CREATE DATABASE MEDICATION
            # =================================================

            medication = Medication(

                prescription_id=(
                    prescription.id
                ),

                user_id=(
                    current_user.id
                ),

                name=name,

                strength=strength,

                dose=dose,

                frequency=frequency,

                duration=duration,

                route=route,

                instructions=instructions,

                start_date=(
                    schedule.get(
                        "start_date"
                    )
                ),

                end_date=(
                    schedule.get(
                        "end_date"
                    )
                ),

                doses_per_day=(
                    schedule.get(
                        "doses_per_day"
                    )
                ),

                total_doses=(
                    schedule.get(
                        "total_doses"
                    )
                )
            )


            db.add(
                medication
            )


            created_medications.append(
                medication
            )


        # ====================================================
        # 13. COMMIT
        # ====================================================

        db.commit()


        # ====================================================
        # 14. REFRESH
        # ====================================================

        db.refresh(
            prescription
        )


        for medication in created_medications:

            db.refresh(
                medication
            )


        # ====================================================
        # 15. RESPONSE
        # ====================================================

        return {

            "success": True,

            "message": (
                "Medical report uploaded "
                "and processed successfully."
            ),

            "prescription_id": (
                prescription.id
            ),

            "user_id": (
                current_user.id
            ),

            "filename": (
                file.filename
            ),

            "stored_filename": (
                unique_filename
            ),

            "extracted_text": (
                extracted_text
            ),

            "structured_data": (
                structured_data.model_dump()
            ),

            "medications_created": (
                len(created_medications)
            )
        }


    # ========================================================
    # FASTAPI ERROR
    # ========================================================

    except HTTPException:

        db.rollback()


        if (
            file_path
            and os.path.exists(file_path)
        ):

            try:

                os.remove(
                    file_path
                )

            except Exception:

                pass


        raise


    # ========================================================
    # GENERAL ERROR
    # ========================================================

    except Exception as e:

        db.rollback()


        if (
            file_path
            and os.path.exists(file_path)
        ):

            try:

                os.remove(
                    file_path
                )

            except Exception:

                pass


        print(
            "\nREPORT PROCESSING ERROR:"
        )

        print(
            str(e)
        )


        raise HTTPException(
            status_code=500,
            detail=str(e)
        )