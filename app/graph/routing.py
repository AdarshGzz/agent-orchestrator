from typing import Literal

from pydantic import BaseModel, Field
from app.graph.state import AgentState


AgentName = Literal[
    "research_agent",
    "analysis_agent",
    "execution_agent",
    "report_agent",
]

NextStep = Literal[
    "research_agent",
    "analysis_agent",
    "execution_agent",
    "report_agent",
    "FINISH",
]


class SupervisorDecision(BaseModel):
    next_agent: NextStep = Field(
        description="The next specialist agent to execute, or FINISH."
    )

    reasoning: str = Field(
        description="Brief explanation for selecting the next step."
    )



def route_supervisor(state: AgentState) -> NextStep:
    """
    Determine the next graph destination
    based on the Supervisor Agent's decision.
    """

    # Stop once the final response exists.
    if state.get("final_response"):
        return "FINISH"

    # Stop if the workflow has encountered an error.
    if state.get("error"):
        return "FINISH"

    next_agent = state.get("current_agent")

    valid_routes = {
        "research_agent",
        "analysis_agent",
        "execution_agent",
        "report_agent",
        "FINISH",
    }

    if next_agent not in valid_routes:
        raise ValueError(
            f"Invalid supervisor routing decision: {next_agent}"
        )

    # Do not allow normal termination without a report.
    if next_agent == "FINISH":
        return "report_agent"

    return next_agent