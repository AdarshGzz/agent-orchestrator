from app.graph.builder import build_graph


def main():
    graph = build_graph()

    initial_state = {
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

    print("\n=== STARTING LANGGRAPH WORKFLOW ===")

    final_state = graph.invoke(
        initial_state,
        config={"recursion_limit": 25},
    )

    print("\n=== WORKFLOW RESULTS ===")

    print("Routing decisions:", final_state["step_count"])
    print("Agent outputs:", list(final_state["agent_outputs"].keys()))
    print("Error:", final_state["error"])
    print("Final response exists:", bool(final_state["final_response"]))

    print("\n=== FINAL RESPONSE ===")
    print(final_state["final_response"])


if __name__ == "__main__":
    main()