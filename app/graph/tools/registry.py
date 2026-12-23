from typing import TypedDict


class ToolDefinition(TypedDict):
    name: str
    allowed_agent: str
    requires_approval: bool
    description: str


TOOL_REGISTRY: dict[str, ToolDefinition] = {
    "web_search": {
        "name": "web_search",
        "allowed_agent": "research_agent",
        "requires_approval": False,
        "description": "Search the web for relevant information.",
    },
    "fetch_webpage": {
        "name": "fetch_webpage",
        "allowed_agent": "research_agent",
        "requires_approval": False,
        "description": "Retrieve content from a webpage.",
    },
    "search_memory": {
        "name": "search_memory",
        "allowed_agent": "research_agent",
        "requires_approval": False,
        "description": "Retrieve relevant long-term memories.",
    },
    "calculator": {
        "name": "calculator",
        "allowed_agent": "analysis_agent",
        "requires_approval": False,
        "description": "Perform mathematical calculations.",
    },
    "save_report": {
        "name": "save_report",
        "allowed_agent": "execution_agent",
        "requires_approval": False,
        "description": "Save a report.",
    },
    "list_reports": {
        "name": "list_reports",
        "allowed_agent": "execution_agent",
        "requires_approval": False,
        "description": "List saved reports.",
    },
    "delete_report": {
        "name": "delete_report",
        "allowed_agent": "execution_agent",
        "requires_approval": True,
        "description": "Delete a report after human approval.",
    },
}


def get_tool_definition(tool_name: str) -> ToolDefinition:
    if tool_name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: {tool_name}")

    return TOOL_REGISTRY[tool_name]


def can_agent_use_tool(agent_name: str, tool_name: str) -> bool:
    tool = get_tool_definition(tool_name)

    return tool["allowed_agent"] == agent_name


def requires_human_approval(tool_name: str) -> bool:
    tool = get_tool_definition(tool_name)

    return tool["requires_approval"]