import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.schemas.medicine import MedicationExtraction


load_dotenv()

# The SDK automatically detects GEMINI_API_KEY or GOOGLE_API_KEY from environment
client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY")
)


SYSTEM_PROMPT = """
You are a medical prescription information extraction system.

Your job is ONLY to extract information that is explicitly present
in the provided prescription text.

Do NOT:
- diagnose the patient
- prescribe medicines
- change dosage
- infer missing information
- invent medicine names
- invent dosage or frequency

If a field is not clearly present, return null.

Extract:
- medicine name
- strength
- dose
- frequency
- duration
- route
- additional instructions.
"""


def extract_medications(
    prescription_text: str
) -> MedicationExtraction:

    if not prescription_text.strip():
        return MedicationExtraction(
            medications=[]
        )

    user_prompt = (
        "Extract medication information from "
        "the following prescription text:\n\n"
        + prescription_text
    )

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=MedicationExtraction,
        ),
    )

    return response.parsed

