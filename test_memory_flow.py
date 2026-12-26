import uuid

from langgraph.checkpoint.postgres import PostgresSaver

from app.graph.builder import build_graph
from app.graph.checkpointer import get_checkpoint_db_url


def main():
    thread_id = str(uuid.uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "recursion_limit": 25,
    }

    initial_state = {
        "run_id": str(uuid.uuid4()),
        "thread_id": thread_id,
        "user_request": (
            "Recommend a backend architecture for my next "
            "application based on my technology preferences."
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

    with PostgresSaver.from_conn_string(
        get_checkpoint_db_url()
    ) as checkpointer:

        graph = build_graph(checkpointer=checkpointer)

        print("\n=== EXECUTING MEMORY-AWARE WORKFLOW ===")

        final_state = graph.invoke(
            initial_state,
            config=config,
        )

        print("\n=== WORKFLOW RESULTS ===")
        print("Thread ID:", thread_id)
        print("Routing decisions:", final_state["step_count"])
        print("Agent outputs:", list(final_state["agent_outputs"].keys()))
        print("Error:", final_state["error"])

        print("\n=== MEMORY VERIFICATION ===")
        print("Retrieved memories:", final_state["memory_context"])

        response = final_state["final_response"] or ""

        print("Final response exists:", bool(response))
        print("Mentions FastAPI:", "fastapi" in response.lower())
        print("Mentions PostgreSQL:", "postgresql" in response.lower())

        print("\n=== RESPONSE PREVIEW ===")
        print(response[:1000])

        checkpoint = graph.get_state(config)

        print("\n=== CHECKPOINT VERIFICATION ===")
        print(
            "Saved memory context:",
            checkpoint.values.get("memory_context"),
        )


if __name__ == "__main__":
    main()
