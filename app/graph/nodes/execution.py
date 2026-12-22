from langchain_core.messages import HumanMessage, SystemMessage

from app.core.logging import get_logger
from app.graph.state import AgentState
from app.graph.prompts.execution import EXECUTION_SYSTEM_PROMPT
from app.services.llm import get_llm


logger = get_logger(__name__)


def execution_node(state: AgentState) -> dict:
    """
    Interpret an application operation request
    and prepare an execution proposal.

    No tools are executed at this stage.
    """

    logger.info("Execution Agent started")

    user_request = state["user_request"]

    messages = [
        SystemMessage(content=EXECUTION_SYSTEM_PROMPT),
        HumanMessage(content=user_request),
    ]

    llm = get_llm()

    response = llm.invoke(messages)

    execution_proposal = response.content

    logger.info("Execution Agent proposal generated")

    return {
        "agent_outputs": {
            **state.get("agent_outputs", {}),
            "execution_agent": execution_proposal,
        }
    }