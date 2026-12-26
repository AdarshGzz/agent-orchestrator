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

    with PostgresSaver.from_conn_string(
        get_checkpoint_db_url()
    ) as checkpointer:

        graph = build_graph(checkpointer=checkpointer)

        # First conversation turn
        first_state = {
            "run_id": str(uuid.uuid4()),
            "thread_id": thread_id,
            "user_request": (
                "Compare PostgreSQL and MongoDB "
                "for an e-commerce application."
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

        print("\n=== FIRST TURN ===")

        result1 = graph.invoke(first_state, config=config)

        print("First response exists:", bool(result1["final_response"]))
        print("History length:", len(result1["messages"]))

        # Second conversation turn
        # Preserve history, reset turn-specific state.
        second_state = {
            "run_id": str(uuid.uuid4()),
            "thread_id": thread_id,
            "user_request": (
                "Now explain the indexing differences "
                "between those two databases."
            ),
            "messages": result1["messages"],
            "current_agent": None,
            "task_plan": [],
            "agent_outputs": {},
            "memory_context": [],
            "pending_action": None,
            "final_response": None,
            "step_count": 0,
            "error": None,
        }

        print("\n=== SECOND TURN ===")

        result2 = graph.invoke(second_state, config=config)

        print("Second response exists:", bool(result2["final_response"]))
        print("History length:", len(result2["messages"]))
        print("Agent outputs:", list(result2["agent_outputs"].keys()))

        print("\n=== SECOND RESPONSE PREVIEW ===")
        print(result2["final_response"][:1000])

        # Verify checkpoint history
        checkpoint = graph.get_state(config)

        print("\n=== CHECKPOINT VERIFICATION ===")
        print("Saved history length:", len(checkpoint.values["messages"]))
        print(
            "Saved final response:",
            bool(checkpoint.values["final_response"])
        )


if __name__ == "__main__":
    main()