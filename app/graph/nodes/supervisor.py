import json

from langchain_core.messages import HumanMessage, SystemMessage

from app.graph.state import AgentState
from app.graph.routing import SupervisorDecision
from app.graph.prompts.supervisor import SUPERVISOR_SYSTEM_PROMPT
from app.services.llm import get_llm
from app.core.logging import get_logger


logger = get_logger(__name__)

MAX_SUPERVISOR_STEPS = 8


def supervisor_node(state: AgentState) -> dict:
    """
    Analyze the current workflow state and select
    the next specialist agent.
    """

    step_count = state.get("step_count", 0)

    # Prevent unlimited supervisor routing.
    if step_count >= MAX_SUPERVISOR_STEPS:
        logger.warning("Supervisor routing limit reached")

        return {
            "current_agent": "FINISH",
            "error": "Maximum supervisor routing steps reached",
        }

    # Prepare context for the supervisor.
    context = {
        "user_request": state["user_request"],
        "conversation_history": state.get("messages", []),
        "memory_context": state.get("memory_context", []),
        "task_plan": state.get("task_plan", []),
        "agent_outputs": state.get("agent_outputs", {}),
        "current_agent": state.get("current_agent"),
        "step_count": step_count,
    }

    messages = [
        SystemMessage(content=SUPERVISOR_SYSTEM_PROMPT),
        HumanMessage(content=json.dumps(context, default=str)),
    ]

    # Request a structured routing decision.
    llm = get_llm()

    structured_llm = llm.with_structured_output(
        SupervisorDecision
    )

    decision = structured_llm.invoke(messages)

    logger.info(
        "Supervisor selected: %s",
        decision.next_agent,
    )

    return {
        "current_agent": decision.next_agent,
        "step_count": step_count + 1,
    }