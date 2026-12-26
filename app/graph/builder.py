from langgraph.graph import StateGraph, START, END

from app.graph.state import AgentState
from app.graph.routing import route_supervisor

from app.graph.nodes.supervisor import supervisor_node
from app.graph.nodes.research import research_node
from app.graph.nodes.analysis import analysis_node
from app.graph.nodes.execution import execution_node
from app.graph.nodes.report import report_node
from app.graph.nodes.context import load_context_node


def build_graph(checkpointer=None):

    """
    Build and compile the multi-agent orchestration graph.
    """

    workflow = StateGraph(AgentState)

    # Register nodes
    workflow.add_node("load_context", load_context_node)
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("research_agent", research_node)
    workflow.add_node("analysis_agent", analysis_node)
    workflow.add_node("execution_agent", execution_node)
    workflow.add_node("report_agent", report_node)

    # Entry point
    workflow.add_edge(START, "load_context")
    workflow.add_edge("load_context", "supervisor")

    # Supervisor-controlled routing
    workflow.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "research_agent": "research_agent",
            "analysis_agent": "analysis_agent",
            "execution_agent": "execution_agent",
            "report_agent": "report_agent",
            "FINISH": END,
        },
    )

    # Specialists return control to supervisor
    workflow.add_edge("research_agent", "supervisor")
    workflow.add_edge("analysis_agent", "supervisor")
    workflow.add_edge("execution_agent", "supervisor")
    workflow.add_edge("report_agent", END)

    return workflow.compile(checkpointer=checkpointer)