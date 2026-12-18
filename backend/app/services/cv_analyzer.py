from groq import APIError, AsyncGroq
from pydantic import ValidationError

from app.core.config import get_settings
from app.schemas.cv import CVProfile

MAX_CV_TEXT_CHARS = 30_000


class CVAnalysisError(RuntimeError):
    """Raised when the CV cannot be analyzed by the language model."""


class CVAnalysisNotConfiguredError(CVAnalysisError):
    """Raised when the Groq API key has not been configured."""


class CVTextTooLongError(CVAnalysisError):
    """Raised when extracted CV text exceeds the safe model input limit."""


SYSTEM_PROMPT = """You are an expert CV analyst helping engineering students prepare for
final-year project (PFE) internships. Extract only facts explicitly supported by the CV.
Never invent names, dates, qualifications, skills, employers, or achievements. If a field
is missing or unclear, use an empty string, null, or an empty list as appropriate. Keep
summaries concise. Return one valid JSON object matching the requested schema, without
Markdown fences or additional commentary."""


def _profile_schema() -> dict:
    return CVProfile.model_json_schema()


async def analyze_cv_text(text: str) -> CVProfile:
    """Analyze extracted CV text with Groq and validate the structured response."""
    cleaned_text = text.strip()
    if not cleaned_text:
        raise CVAnalysisError("The CV contains no text to analyze.")
    if len(cleaned_text) > MAX_CV_TEXT_CHARS:
        raise CVTextTooLongError(
            f"The extracted CV text exceeds the {MAX_CV_TEXT_CHARS:,}-character limit."
        )

    settings = get_settings()
    if not settings.groq_api_key:
        raise CVAnalysisNotConfiguredError(
            "Groq is not configured. Set GROQ_API_KEY in your local .env file."
        )

    client = AsyncGroq(
        api_key=settings.groq_api_key,
        timeout=settings.groq_timeout_seconds,
    )
    try:
        completion = await client.chat.completions.create(
            model=settings.groq_model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        "Analyze this CV and return a JSON object matching this schema:\n"
                        f"{_profile_schema()}\n\nCV TEXT:\n{cleaned_text}"
                    ),
                },
            ],
        )
    except APIError as exc:
        raise CVAnalysisError("The Groq service could not complete the CV analysis.") from exc
    finally:
        await client.close()

    content = completion.choices[0].message.content
    if not content:
        raise CVAnalysisError("Groq returned an empty analysis.")

    try:
        return CVProfile.model_validate_json(content)
    except ValidationError as exc:
        raise CVAnalysisError("Groq returned a response that did not match the CV schema.") from exc
