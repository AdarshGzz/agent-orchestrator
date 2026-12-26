import json

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.logging import get_logger
from app.graph.state import AgentState
from app.graph.prompts.report import REPORT_SYSTEM_PROMPT
from app.services.llm import get_llm


logger = get_logger(__name__)


def report_node(state: AgentState) -> dict:
    """
    Consolidate specialist outputs into a final
    user-facing response.
    """

    logger.info("Report Agent started")

    user_request = state["user_request"]

    agent_outputs = state.get("agent_outputs", {})

    context = {
        "user_request": user_request,
        "conversation_history": state.get("messages", []),
        "memory_context": state.get("memory_context", []),
        "specialist_outputs": agent_outputs,
    }

    messages = [
        SystemMessage(content=REPORT_SYSTEM_PROMPT),
        HumanMessage(content=json.dumps(context, default=str)),
    ]

    llm = get_llm()

    response = llm.invoke(messages)

    final_response = response.content

    logger.info("Report Agent completed")


    conversation_history = state.get("messages", [])

    updated_history = [
        *conversation_history,
        {
            "role": "user",
            "content": user_request,
        },
        {
            "role": "assistant",
            "content": final_response,
        },
    ]

    return {
        "final_response": final_response,
        "messages": updated_history,
        "agent_outputs": {
            **agent_outputs,
            "report_agent": final_response,
        },
    }