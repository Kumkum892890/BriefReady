import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Load .env from the backend folder
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def generate_ai_response(prompt: str) -> str:
    """
    Send a prompt to Google Gemini and return its response.
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Check your backend .env file."
        )

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text.strip()

    except RuntimeError:
        raise

    except Exception as error:
        status_code = getattr(error, "code", None) or getattr(error, "status_code", None)
        if status_code == 401 or "401 UNAUTHENTICATED" in str(error):
            raise RuntimeError(
                "Google Gemini rejected the configured API key (401 Unauthorized). "
                "Set a valid GOOGLE_API_KEY in the Render service environment."
            ) from None

        if status_code == 403 or "403 PERMISSION_DENIED" in str(error):
            raise RuntimeError(
                "Google Gemini denied access to this model (403). Check the key's "
                "Gemini API access and project restrictions."
            ) from None

        if status_code == 429 or "429 RESOURCE_EXHAUSTED" in str(error):
            raise RuntimeError(
                "Google Gemini's request quota is exhausted (429). Check the API "
                "project's quota and billing settings."
            ) from None

        raise RuntimeError(
            f"Gemini API request failed ({type(error).__name__}). "
            "Check GOOGLE_API_KEY and the Gemini API access for its project."
        ) from None
