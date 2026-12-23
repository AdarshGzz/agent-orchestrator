from typing import TypedDict
from uuid import UUID

class ReportData(TypedDict):
    title: str
    content: str


def save_report(report: ReportData) -> dict:
    """
    Save a report.

    PostgreSQL implementation will be added in Phase 4.
    """

    if not isinstance(report, dict):
        raise ValueError("Report must be a dictionary")

    title = report.get("title")
    content = report.get("content")

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Report title cannot be empty")

    if len(title) > 200:
        raise ValueError("Report title exceeds 200 characters")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Report content cannot be empty")

    if len(content) > 50000:
        raise ValueError("Report content exceeds 50000 characters")

def list_reports() -> dict:
    """
    List saved reports.

    PostgreSQL implementation will be added in Phase 4.
    """

    return {
        "tool": "list_reports",
        "status": "NOT_IMPLEMENTED",
        "message": "Report persistence will be implemented in Phase 4.",
    }


def delete_report(report_id: str) -> dict:
    """
    Delete a report.

    Human approval enforcement will be added in Phase 6.
    """
    if not isinstance(report_id, str) or not report_id.strip():
        raise ValueError("Report ID cannot be empty")

    try:
        UUID(report_id)
    except ValueError:
        raise ValueError("Report ID must be a valid UUID")