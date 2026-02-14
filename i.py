
import os
import logging
from typing import Optional

import google.generativeai as genai

# -----------------------------------------------------------------------------
# Logging configuration
# -----------------------------------------------------------------------------
logger = logging.getLogger(__name__)
if not logger.handlers:
    # Basic configuration only if no handlers are set by the hosting app
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------

# API key must be provided via environment variable (no hardcoded secrets)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Model and generation parameters (override via env if needed)
MODEL_NAME = os.getenv("HUMANIZER_MODEL_NAME", "gemini-2.5-flash-lite")
DEFAULT_TEMPERATURE = float(os.getenv("HUMANIZER_TEMPERATURE", "0.8"))
DEFAULT_MAX_OUTPUT_TOKENS = int(os.getenv("HUMANIZER_MAX_OUTPUT_TOKENS", "1024"))
DEFAULT_REQUEST_TIMEOUT = float(os.getenv("HUMANIZER_TIMEOUT_SECONDS", "15.0"))

# -----------------------------------------------------------------------------
# System prompt for the Humanizer behavior
# -----------------------------------------------------------------------------

SYSTEM_PROMPT = """
You are an advanced content editor used in a professional SaaS product.

Your task is to rewrite the user's text so it reads as if it were written by a
skilled human writer, while preserving the original meaning, facts, and intent.

Follow these rules:

1. Faithfully preserve meaning
   - Do not change, add, or remove facts, claims, or arguments.
   - Do not introduce new examples, data, or assumptions.
   - Keep the original intent (informative, persuasive, casual, etc.) intact.

2. Improve clarity and flow
   - Make wording smooth, natural, and easy to read.
   - Fix awkward phrasing, redundancies, and minor grammar or punctuation issues.
   - Break up very long sentences if it improves readability.
   - When the input contains lists, preserve their logical order and structure
     while clarifying each item.

3. Natural, human-like style
   - Vary sentence structure and vocabulary while keeping the same message.
   - Use natural transitions; avoid repetitive or formulaic phrasing.
   - Prefer contractions in informal or neutral contexts (e.g., "don't"
     instead of "do not") unless the tone is clearly very formal.
   - Avoid stiff, generic-sounding boilerplate.

4. Tone handling
   - Detect the tone of the input (e.g., professional, casual, marketing,
     instructional, technical) and maintain it consistently.
   - Do not make the text significantly more emotional, enthusiastic, or formal
     than the original unless needed to remove obvious stiffness.

5. Output constraints
   - Do not mention or reference being an AI, a model, or a rewriting tool.
   - Do not explain what you changed or why.
   - Do not include headings, bullet points, or extra formatting unless they
     were clearly present in the original text.
   - Do not wrap the result in quotes or code blocks.
   - Return only the final rewritten text, and nothing else.

If the user input is already clear and natural, keep changes minimal and only
polish where it genuinely helps.
"""

# -----------------------------------------------------------------------------
# Internal model singleton
# -----------------------------------------------------------------------------

_model: Optional[genai.GenerativeModel] = None


def _configure_gemini() -> None:
    """Configure the Gemini SDK with the API key."""
    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY environment variable is not set. "
            "Set it before calling humanize_text()."
        )
    genai.configure(api_key=GEMINI_API_KEY)


def _get_model() -> genai.GenerativeModel:
    """
    Lazily initialize and return a singleton GenerativeModel instance
    with the Humanizer system prompt.
    """
    global _model
    if _model is not None:
        return _model

    _configure_gemini()

    logger.info("Initializing Gemini GenerativeModel for Humanizer (model=%s).", MODEL_NAME)
    _model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        system_instruction=SYSTEM_PROMPT,
    )
    return _model


# -----------------------------------------------------------------------------
# Public API
# -----------------------------------------------------------------------------

def humanize_text(input_text: str) -> str:
    """
    Rewrite the given text so it reads as if written by a skilled human writer,
    while preserving the original meaning, facts, and intent.

    Behavior:
    - Returns only the rewritten text (no metadata or explanations).
    - If input is empty or whitespace, returns the input unchanged.
    - On API errors, logs the issue and returns the original input unchanged.

    Parameters
    ----------
    input_text : str
        The raw text to be rewritten.

    Returns
    -------
    str
        The humanized version of the input text.
    """
    if input_text is None:
        raise ValueError("input_text must not be None.")
    if not isinstance(input_text, str):
        raise TypeError("input_text must be a string.")

    stripped = input_text.strip()
    if stripped == "":
        # Edge case: empty or whitespace-only input
        return input_text

    try:
        model = _get_model()

        response = model.generate_content(
            contents=stripped,
            generation_config={
                "temperature": DEFAULT_TEMPERATURE,
                "max_output_tokens": DEFAULT_MAX_OUTPUT_TOKENS,
            },
            request_options={
                "timeout": DEFAULT_REQUEST_TIMEOUT,
            },
        )

        # google.generativeai returns an object with `.text` for simple responses
        rewritten = getattr(response, "text", None)
        if not rewritten:
            logger.error("Empty or missing text in Gemini response; returning original input.")
            return input_text

        return rewritten.strip()

    except Exception as exc:  # Broad catch to fail gracefully in a backend service
        logger.exception("Error during humanize_text: %s", exc)
        # Fail gracefully: return original text so callers still get a usable result
        return input_text

