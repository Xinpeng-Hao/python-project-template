from langgraph.graph.state import CompiledStateGraph


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[str, CompiledStateGraph] = {}

    def register(self, name: str, graph: CompiledStateGraph) -> None:
        if name in self._agents:
            raise ValueError(f"Duplicate agent: {name}")
        self._agents[name] = graph

    def get(self, name: str) -> CompiledStateGraph:
        if name not in self._agents:
            raise ValueError(f"Unknown agent: {name}")
        return self._agents[name]
