import uuid
import sys

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver

from app.graph.checkpointer import get_checkpoint_db_url


def first_step(state: dict) -> dict:
    return {"step": 1, "message": "First step completed"}


def second_step(state: dict) -> dict:
    return {"step": 2, "message": "Second step completed"}


def build_test_graph(checkpointer):
    workflow = StateGraph(dict)

    workflow.add_node("first_step", first_step)
    workflow.add_node("second_step", second_step)

    workflow.add_edge(START, "first_step")
    workflow.add_edge("first_step", "second_step")
    workflow.add_edge("second_step", END)

    return workflow.compile(checkpointer=checkpointer)


def main():
    if len(sys.argv) != 3:
        print("Usage: python test_checkpoint_recovery.py <pause|resume> <thread_id>")
        return

    mode = sys.argv[1]
    thread_id = sys.argv[2]

    if mode not in {"pause", "resume"}:
        raise ValueError("Mode must be pause or resume")

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    with PostgresSaver.from_conn_string(
        get_checkpoint_db_url()
    ) as checkpointer:

        graph = build_test_graph(checkpointer)

        if mode == "pause":
            graph.invoke(
                {"step": 0, "message": "Starting"},
                config=config,
                interrupt_before=["second_step"],
            )

            checkpoint = graph.get_state(config)

            print("Thread ID:", thread_id)
            print("Saved step:", checkpoint.values.get("step"))
            print("Next node:", checkpoint.next)

        elif mode == "resume":
            checkpoint = graph.get_state(config)

            if not checkpoint.values:
                raise ValueError("No saved checkpoint found")

            print("Recovered step:", checkpoint.values.get("step"))
            print("Pending node:", checkpoint.next)

            final_state = graph.invoke(None, config=config)

            print("Final step:", final_state["step"])
            print("Final message:", final_state["message"])



if __name__ == "__main__":
    main()