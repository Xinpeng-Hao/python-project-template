from pathlib import Path

from langchain_core.messages import BaseMessage, SystemMessage


def load_instructions(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def build_messages(prompt: str, messages: list[BaseMessage]) -> list[BaseMessage]:
    return [SystemMessage(content=prompt), *messages]
