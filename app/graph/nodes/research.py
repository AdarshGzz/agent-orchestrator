from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from app.core.logging import get_logger
from app.graph.state import AgentState
from app.graph.prompts.research import RESEARCH_SYSTEM_PROMPT
from app.services.llm import get_llm


logger = get_logger(__name__)


def research_node(state: AgentState) -> dict:
    """
    Execute research-related reasoning and return
    findings as a LangGraph state update.
    """

    logger.info("Research Agent started")

    user_request = state["user_request"]
    conversation_history = state.get("messages", [])

    messages = [
        SystemMessage(content=RESEARCH_SYSTEM_PROMPT),
    ]

    # Include previous conversation context.
    for message in conversation_history:
        role = message.get("role")
        content = message.get("content", "")

        if role == "user":
            messages.append(HumanMessage(content=content))

        elif role == "assistant":
            messages.append(AIMessage(content=content))

    # Add the current user request.
    messages.append(HumanMessage(content=user_request))

    llm = get_llm()

    response = llm.invoke(messages)

    research_output = response.content

    logger.info("Research Agent completed")

    return {
        "agent_outputs": {
            **state.get("agent_outputs", {}),
            "research_agent": research_output,
        }
    }