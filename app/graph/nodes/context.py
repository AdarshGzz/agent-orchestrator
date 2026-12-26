from app.core.logging import get_logger
from app.graph.state import AgentState
from app.services.memory import search_memories


logger = get_logger(__name__)


def load_context_node(state: AgentState) -> dict:
    """
    Retrieve relevant semantic memories for the current task.
    """

    logger.info("Loading semantic memory context")

    user_request = state["user_request"]

    memories = search_memories(
        query=user_request,
        limit=5,
    )

    memory_context = [
        memory["content"]
        for memory in memories
    ]

    logger.info(
        "Loaded %s semantic memories",
        len(memory_context),
    )

    return {
        "memory_context": memory_context,
    }