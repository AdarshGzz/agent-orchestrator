from app.graph.nodes.research import research_node
from app.graph.nodes.analysis import analysis_node


state = {
    "run_id": "test-run-001",
    "thread_id": "test-thread-001",
    "user_request": (
        "Compare PostgreSQL and MongoDB for an e-commerce "
        "application and recommend the better database."
    ),
    "messages": [],
    "current_agent": None,
    "task_plan": [],
    "agent_outputs": {},
    "memory_context": [],
    "pending_action": None,
    "final_response": None,
    "step_count": 0,
    "error": None,
}


print("\n=== RESEARCH AGENT ===")

research_result = research_node(state)

state.update(research_result)

print("Research completed.")
print("Available outputs:", list(state["agent_outputs"].keys()))


print("\n=== ANALYSIS AGENT ===")

analysis_result = analysis_node(state)

state.update(analysis_result)

print("Analysis completed.")
print("Available outputs:", list(state["agent_outputs"].keys()))


print("\n=== ANALYSIS RESULT ===")

print(state["agent_outputs"]["analysis_agent"])