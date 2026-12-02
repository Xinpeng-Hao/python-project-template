from langchain_core.tools import tool

from ..workflows.normalize import process_text


@tool
def clean_text(text: str) -> str:
    """Normalize spaces in text and return the result."""
    return process_text(text)
