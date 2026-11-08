import io
import logging

import pdfplumber
from google import genai
from django.conf import settings

logger = logging.getLogger(__name__)


def extract_cv_text(file_obj) -> str:
    """Extract plain text from a CV PDF."""
    if hasattr(file_obj, "open") and hasattr(file_obj, "read"):
        file_obj.open("rb")
        try:
            content = file_obj.read()
        finally:
            file_obj.close()
    elif hasattr(file_obj, "read"):
        content = file_obj.read()
    else:
        content = file_obj

    text_parts = []
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    text = "\n\n".join(text_parts).strip()
    if not text:
        raise ValueError("Could not extract any text from the CV PDF.")
    return text


def generate_cover_letter(
    cv_text: str,
    job_title: str,
    company_name: str,
    job_description: str,
) -> str:
    api_key = getattr(settings, "GEMINI_API_KEY", None)
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=api_key)

    prompt = f"""You are an expert career coach. Write a concise, professional
cover letter (250-300 words) for the following job application.

Rules:
- Use ONLY facts present in the candidate's CV. Do not invent experience.
- Match 2-3 of the candidate's strongest experiences/skills to the job.
- Do not include placeholders like [Company Name]; use the real names.
- Output only the cover letter body (no subject line, no markdown).

Job title: {job_title}
Company: {company_name}

Job description:
{job_description}

Candidate CV:
{cv_text}
"""

    try:
        interaction = client.interactions.create(
            model="gemini-3.8-flash",
            input=prompt,
        )
        letter = (interaction.output_text or "").strip()
    except Exception:
        logger.exception("Gemini cover letter generation failed")
        raise RuntimeError(
            "Could not generate a cover letter right now. "
            "Please write one manually or try again later."
        )

    if not letter:
        raise RuntimeError("The AI returned an empty cover letter.")

    return letter