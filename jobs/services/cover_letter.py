
import io
import logging

import pdfplumber

logger = logging.getLogger(__name__)


def extract_cv_text(file_obj) -> str:
    """Extract plain text from a CV PDF."""

    if not file_obj:
        raise ValueError("No CV uploaded.")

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

    if not content:
        raise ValueError("The CV file is empty.")

    text_parts = []

    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text_parts.append(page_text)

    text = "\n\n".join(text_parts).strip()

    if not text:
        raise ValueError(
            "Could not extract text from the CV PDF."
        )

    return text
