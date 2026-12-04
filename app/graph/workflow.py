from langgraph.graph import StateGraph, START, END

from app.graph.state import NexusState
from app.graph.nodes import (
    planner_node,
    research_node,
    rag_node,
    answer_node,
)


def build_workflow():
    workflow = StateGraph(NexusState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("researcher", research_node)
    workflow.add_node("rag", rag_node)
    workflow.add_node("answer", answer_node)

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "rag")
    workflow.add_edge("rag", "answer")
    workflow.add_edge("answer", END)

    return workflow.compile()


nexus_workflow = build_workflow()
