from langchain_core.tools import BaseTool, tool

from ...config import Settings
from .registry import AgentRegistry
from .runtime import run_turn


def delegate_tool(
    registry: AgentRegistry, name: str, description: str, settings: Settings
) -> BaseTool:
    """Expose only the declared child agent as a tool of its parent."""

    @tool(name, description=description)
    async def delegate(text: str) -> str:
        return await run_turn(
            registry.get(name),
            text,
            turn_timeout_seconds=settings.turn_timeout_seconds,
            recursion_limit=settings.recursion_limit,
            max_tool_calls=settings.max_tool_calls,
            max_agent_depth=settings.max_agent_depth,
        )

    return delegate
