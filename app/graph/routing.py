from typing import Literal

from pydantic import BaseModel, Field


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