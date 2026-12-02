from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass


@dataclass
class TurnBudget:
    remaining_tool_calls: int
    max_depth: int


_budget: ContextVar[TurnBudget | None] = ContextVar("turn_budget", default=None)
_depth: ContextVar[int] = ContextVar("agent_depth", default=0)


@contextmanager
def agent_scope(max_tool_calls: int, max_agent_depth: int) -> Iterator[None]:
    current = _budget.get()
    depth = _depth.get()
    if current is None:
        current = TurnBudget(max_tool_calls, max_agent_depth)
    if depth >= current.max_depth:
        raise ValueError("Agent delegation depth exceeded")
    budget_token = _budget.set(current)
    depth_token = _depth.set(depth + 1)
    try:
        yield
    finally:
        _depth.reset(depth_token)
        _budget.reset(budget_token)


def reserve_tool_calls(count: int) -> bool:
    budget = _budget.get()
    if budget is None:
        return True
    if count > budget.remaining_tool_calls:
        return False
    budget.remaining_tool_calls -= count
    return True
