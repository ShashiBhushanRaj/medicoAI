import json
import os
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.reports.schemas import MedicalReportData


# ============================================================
# LOAD ENVIRONMENT
# ============================================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is not set. "
        "Please add GEMINI_API_KEY=your_key to backend/.env"
    )


# ============================================================
# GEMINI CLIENT
# ============================================================

client = genai.Client(
    api_key=GEMINI_API_KEY
)


# ============================================================
# SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are a medical document information extraction system.

Your ONLY task is to extract information explicitly written
in the supplied medical report.

DO NOT diagnose the patient.

DO NOT infer information.

DO NOT invent information.

DO NOT calculate missing values.

If a field is not explicitly present, return null.

Return ONLY valid JSON matching the supplied schema.

============================================================
MEDICATION EXTRACTION RULES
============================================================

Every medication MUST be represented as a separate object.

Each medication object MUST contain:

{
    "name": null,
    "strength": null,
    "dose": null,
    "frequency": null,
    "duration": null,
    "route": null,
    "instructions": null
}

VERY IMPORTANT:

Do NOT put the entire medication sentence inside "name".

For example, if the report contains:

Paracetamol 500 mg, 1 tablet, twice daily, 5 days

you MUST return:

{
    "name": "Paracetamol",
    "strength": "500 mg",
    "dose": "1 tablet",
    "frequency": "twice daily",
    "duration": "5 days",
    "route": null,
    "instructions": null
}

Another example:

Amoxicillin 500 mg - take 1 capsule three times daily
for 7 days orally after food.

Return:

{
    "name": "Amoxicillin",
    "strength": "500 mg",
    "dose": "1 capsule",
    "frequency": "three times daily",
    "duration": "7 days",
    "route": "oral",
    "instructions": "after food"
}

============================================================
MEDICATION FIELD DEFINITIONS
============================================================

name:
Only the medicine/drug name.

Examples:
"Paracetamol"
"Amoxicillin"
"Azithromycin"

strength:
The strength/concentration of the medicine.

Examples:
"500 mg"
"250 mg"
"5 mg/5 mL"

dose:
The amount taken at one time.

Examples:
"1 tablet"
"2 capsules"
"5 mL"

frequency:
How often the medicine is taken.

Examples:
"once daily"
"twice daily"
"three times daily"
"every 8 hours"

duration:
How long the medicine should be taken.

Examples:
"5 days"
"7 days"
"2 weeks"

route:
Route of administration if explicitly written.

Examples:
"oral"
"intravenous"
"intramuscular"
"topical"

instructions:
Additional explicitly written instructions.

Examples:
"after food"
"before breakfast"
"at bedtime"

============================================================
IMPORTANT
============================================================

If the report contains a medication table, preserve the
relationship between each row and its corresponding fields.

For example:

Medicine | Strength | Dose | Frequency | Duration

Paracetamol | 500 mg | 1 tablet | Twice daily | 5 days

MUST become:

{
    "name": "Paracetamol",
    "strength": "500 mg",
    "dose": "1 tablet",
    "frequency": "Twice daily",
    "duration": "5 days",
    "route": null,
    "instructions": null
}

Do not merge multiple medications together.

Do not put strength, dose, frequency or duration into name.

============================================================
LAB VALUES
============================================================

Each laboratory value MUST contain:

{
    "name": null,
    "value": null,
    "unit": null,
    "reference_range": null,
    "flag": null
}

Only extract values explicitly present in the report.

============================================================
FINAL RULE
============================================================

Return structured data only.

Never add explanations outside the JSON.
"""


# ============================================================
# HELPER: NORMALIZE MEDICATIONS
# ============================================================

def normalize_medications(
    medications: Any
) -> list:
    """
    Ensures medications are returned as separate structured
    objects rather than accidentally keeping the complete
    medication description inside the name field.
    """

    if not medications:
        return []

    normalized = []

    for medication in medications:

        # ----------------------------------------------------
        # Pydantic model
        # ----------------------------------------------------

        if hasattr(medication, "model_dump"):
            medication = medication.model_dump()

        # ----------------------------------------------------
        # Dictionary
        # ----------------------------------------------------

        if not isinstance(medication, dict):
            continue

        normalized_medication = {
            "name": medication.get("name"),
            "strength": medication.get("strength"),
            "dose": medication.get("dose"),
            "frequency": medication.get("frequency"),
            "duration": medication.get("duration"),
            "route": medication.get("route"),
            "instructions": medication.get("instructions"),
        }

        normalized.append(
            normalized_medication
        )

    return normalized


# ============================================================
# EXTRACT MEDICAL INFORMATION
# ============================================================

def extract_medical_information(
    text: str
) -> MedicalReportData:

    # --------------------------------------------------------
    # Validate input
    # --------------------------------------------------------

    if not text or not text.strip():

        raise ValueError(
            "Medical report text is empty."
        )

    # --------------------------------------------------------
    # User prompt
    # --------------------------------------------------------

    user_prompt = f"""
Extract all explicitly available medical information
from the following medical report.

Pay special attention to medication tables and medication
instructions.

For EVERY medication, separate:

- name
- strength
- dose
- frequency
- duration
- route
- instructions

Never put the entire medication description into "name".

MEDICAL REPORT
==============

{text}
"""

    # --------------------------------------------------------
    # Call Gemini
    # --------------------------------------------------------

    try:

        response = client.models.generate_content(

            model="gemini-3.1-flash-lite",

            contents=user_prompt,

            config=types.GenerateContentConfig(

                system_instruction=SYSTEM_PROMPT,

                response_mime_type="application/json",

                response_schema=MedicalReportData,
            ),
        )

    except Exception as e:

        raise RuntimeError(
            f"Gemini API request failed: {str(e)}"
        ) from e

    # --------------------------------------------------------
    # Read response
    # --------------------------------------------------------

    raw_output = response.text

    if not raw_output:

        raise ValueError(
            "Gemini returned an empty response."
        )

    # --------------------------------------------------------
    # Remove accidental markdown fences
    # --------------------------------------------------------

    raw_output = raw_output.strip()

    if raw_output.startswith("```json"):

        raw_output = raw_output[
            len("```json"):
        ]

    elif raw_output.startswith("```"):

        raw_output = raw_output[
            len("```"):
        ]

    if raw_output.endswith("```"):

        raw_output = raw_output[
            :-len("```")
        ]

    raw_output = raw_output.strip()

    # --------------------------------------------------------
    # Parse JSON
    # --------------------------------------------------------

    try:

        data = json.loads(
            raw_output
        )

    except json.JSONDecodeError as e:

        raise ValueError(
            "Gemini returned invalid JSON."
        ) from e

    # --------------------------------------------------------
    # Validate that response is an object
    # --------------------------------------------------------

    if not isinstance(data, dict):

        raise ValueError(
            "Gemini response must be a JSON object."
        )

    # --------------------------------------------------------
    # Guarantee expected top-level fields
    # --------------------------------------------------------

    data.setdefault(
        "report_type",
        None
    )

    data.setdefault(
        "report_date",
        None
    )

    data.setdefault(
        "patient_name",
        None
    )

    data.setdefault(
        "patient_age",
        None
    )

    data.setdefault(
        "patient_gender",
        None
    )

    data.setdefault(
        "findings",
        []
    )

    data.setdefault(
        "diagnoses",
        []
    )

    data.setdefault(
        "medications",
        []
    )

    data.setdefault(
        "lab_values",
        []
    )

    data.setdefault(
        "recommendations",
        []
    )

    # --------------------------------------------------------
    # Normalize medications
    # --------------------------------------------------------

    data["medications"] = normalize_medications(
        data.get("medications")
    )

    # --------------------------------------------------------
    # Validate final structure
    # --------------------------------------------------------

    try:

        medical_report = MedicalReportData(
            **data
        )

    except Exception as e:

        raise ValueError(
            "Medical report data does not match "
            f"the expected schema: {str(e)}"
        ) from e

    # --------------------------------------------------------
    # Return structured medical report
    # --------------------------------------------------------

    return medical_report