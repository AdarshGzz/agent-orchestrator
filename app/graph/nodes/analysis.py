import json

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.logging import get_logger
from app.graph.state import AgentState
from app.graph.prompts.analysis import ANALYSIS_SYSTEM_PROMPT
from app.services.llm import get_llm


logger = get_logger(__name__)


def analysis_node(state: AgentState) -> dict:
    """
    Analyze available research findings and return
    conclusions as a LangGraph state update.
    """

    logger.info("Analysis Agent started")

    user_request = state["user_request"]

    agent_outputs = state.get("agent_outputs", {})

    research_findings = agent_outputs.get(
        "research_agent",
        "No research findings available."
    )

    context = {
        "user_request": user_request,
        "conversation_history": state.get("messages", []),
        "memory_context": state.get("memory_context", []),
        "research_findings": research_findings,
    }

    messages = [
        SystemMessage(content=ANALYSIS_SYSTEM_PROMPT),
        HumanMessage(content=json.dumps(context, default=str)),
    ]

    llm = get_llm()

    response = llm.invoke(messages)

    analysis_output = response.content

    logger.info("Analysis Agent completed")

    return {
        "agent_outputs": {
            **agent_outputs,
            "analysis_agent": analysis_output,
        }
    }