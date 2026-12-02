import asyncio
from collections.abc import Sequence

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.runnables import Runnable, RunnableConfig
from langchain_core.tools import BaseTool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from .context_builder import build_messages
from .guards import agent_scope, reserve_tool_calls
from .state import AgentState


def build_agent(
    model: Runnable[list[BaseMessage], BaseMessage],
    *,
    prompt: str,
    tools: Sequence[BaseTool],
    state_schema: type[AgentState] = AgentState,
) -> CompiledStateGraph:
    """Construct the shared model/tool loop with agent-specific dependencies."""

    async def call_model(state: AgentState, config: RunnableConfig) -> dict[str, list[AIMessage]]:
        response = await model.ainvoke(build_messages(prompt, state["messages"]), config=config)
        if not isinstance(response, AIMessage):
            raise TypeError("Expected the model to return an AIMessage")
        if response.tool_calls and (
            state["remaining_steps"] < 3 or not reserve_tool_calls(len(response.tool_calls))
        ):
            response = AIMessage(content="The agent reached its step limit.")
        return {"messages": [response]}

    graph = StateGraph(state_schema, input_schema=MessagesState)
    graph.add_node("model", call_model)
    graph.add_node("tools", ToolNode(list(tools)))
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", tools_condition, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    return graph.compile()


async def run_turn(
    graph: CompiledStateGraph,
    text: str,
    *,
    turn_timeout_seconds: float,
    recursion_limit: int,
    max_tool_calls: int = 12,
    max_agent_depth: int = 3,
) -> str:
    with agent_scope(max_tool_calls, max_agent_depth):
        async with asyncio.timeout(turn_timeout_seconds):
            result = await graph.ainvoke(
                {"messages": [HumanMessage(content=text)]},
                {"recursion_limit": recursion_limit},
            )
    return result["messages"][-1].text
