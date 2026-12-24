import uuid

from langgraph.checkpoint.postgres import PostgresSaver

from app.graph.builder import build_graph
from app.graph.checkpointer import get_checkpoint_db_url


def main():
    thread_id = str(uuid.uuid4())

    initial_state = {
        "run_id": str(uuid.uuid4()),
        "thread_id": thread_id,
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

    config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "recursion_limit": 25,
    }

    with PostgresSaver.from_conn_string(
        get_checkpoint_db_url()
    ) as checkpointer:

        graph = build_graph(checkpointer=checkpointer)

        print("Thread ID:", thread_id)
        print("\n=== EXECUTING WORKFLOW ===")

        final_state = graph.invoke(initial_state, config=config)

        print("\n=== RESULTS ===")
        print("Routing decisions:", final_state["step_count"])
        print("Agent outputs:", list(final_state["agent_outputs"].keys()))
        print("Error:", final_state["error"])
        print("Final response exists:", bool(final_state["final_response"]))

        checkpoint = graph.get_state(config)

        print("\n=== CHECKPOINT VERIFICATION ===")
        print("Checkpoint exists:", checkpoint is not None)
        print(
            "Saved final response:",
            bool(checkpoint.values.get("final_response"))
        )


if __name__ == "__main__":
    main()