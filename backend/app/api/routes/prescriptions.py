from pathlib import Path
from uuid import uuid4
from app.services.medicine_service import extract_medications
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.ocr_service import extract_text_from_file


router = APIRouter(
    prefix="/prescriptions",
    tags=["Prescriptions"]
)


UPLOAD_DIR = Path("data/prescriptions")

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".pdf"
}


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_prescription(
    file: UploadFile = File(...)
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="No filename provided."
        )


    extension = Path(
        file.filename
    ).suffix.lower()


    if extension not in ALLOWED_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail=(
                "Only JPG, JPEG, PNG and PDF "
                "files are allowed."
            )
        )


    contents = await file.read()


    if len(contents) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=400,
            detail="File size cannot exceed 10 MB."
        )


    file_id = str(uuid4())

    saved_filename = (
        f"{file_id}{extension}"
    )

    file_path = (
        UPLOAD_DIR / saved_filename
    )


    with open(file_path, "wb") as buffer:

        buffer.write(contents)


    try:

        extracted_text = extract_text_from_file(
            str(file_path)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"OCR failed: {str(e)}"
        )


    # --------------------------------
    # Medicine extraction
    # --------------------------------

    try:

        medication_data = extract_medications(
            extracted_text
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Medicine extraction failed: {str(e)}"
        )


    return {

        "message": "Prescription processed successfully.",

        "file_id": file_id,

        "filename": saved_filename,

        "extracted_text": extracted_text,

        "medications": medication_data.model_dump()
    }