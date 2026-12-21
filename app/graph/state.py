from typing import TypedDict, Optional, Any


class AgentState(TypedDict):
    run_id: str
    thread_id: str
    user_request: str

    messages: list[dict[str, str]]

    current_agent: Optional[str]
    task_plan: list[str]

    agent_outputs: dict[str, Any]
    memory_context: list[str]

    pending_action: Optional[dict[str, Any]]

    final_response: Optional[str]

    step_count: int
    error: Optional[str]