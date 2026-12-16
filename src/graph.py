from langgraph.graph import END, START, StateGraph
from langsmith import traceable

from .nodes import (
    fanout,
    orchestrator_node,
    reducer_node,
    research_node,
    route_next,
    router_node,
    worker_node,
)
from .state import State

@traceable
def create_graph():
    """Build the blog-generation graph. The API reuses the compiled graph."""
    graph = StateGraph(State)

    graph.add_node("router", router_node)
    graph.add_node("research", research_node)
    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("worker", worker_node)
    graph.add_node("reducer", reducer_node)

    # The API supplies the topic directly. No interactive input node is needed.
    graph.add_edge(START, "router")
    graph.add_conditional_edges(
        "router",
        route_next,
        {"research": "research", "orchestrator": "orchestrator"},
    )
    graph.add_edge("research", "orchestrator")
    graph.add_conditional_edges("orchestrator", fanout, ["worker"])
    graph.add_edge("worker", "reducer")
    graph.add_edge("reducer", END)

    return graph.compile()
