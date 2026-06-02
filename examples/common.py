import os
from pathlib import Path

from google import genai
from dotenv import load_dotenv


DEFAULT_MODEL = "gemini-3.5-flash"
PROJECT_ROOT = Path(__file__).resolve().parents[1]


load_dotenv(PROJECT_ROOT / ".env")


def get_model() -> str:
    return os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)


def get_client() -> genai.Client:
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY environment variable is required.")
    return genai.Client()
