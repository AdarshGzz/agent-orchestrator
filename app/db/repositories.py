import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Conversation
from datetime import datetime, timezone

from app.db.models import Run
from app.db.models import AgentExecution
from app.db.models import ApprovalRequest
from app.db.models import Report

def create_conversation(
    db: Session,
    title: str,
) -> Conversation:
    """
    Create and persist a new conversation.
    """

    if not title.strip():
        raise ValueError("Conversation title cannot be empty")

    conversation = Conversation(
        title=title.strip(),
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_conversation(
    db: Session,
    conversation_id: uuid.UUID,
) -> Conversation | None:
    """
    Retrieve a conversation by ID.
    """

    return db.get(Conversation, conversation_id)


def list_conversations(
    db: Session,
) -> list[Conversation]:
    """
    Retrieve conversations, newest first.
    """

    statement = (
        select(Conversation)
        .order_by(Conversation.created_at.desc())
    )

    return list(db.scalars(statement).all())


def create_run(
    db: Session,
    conversation_id: uuid.UUID,
    user_request: str,
) -> Run:
    """
    Create a new workflow run.
    """

    if not user_request.strip():
        raise ValueError("User request cannot be empty")

    conversation = get_conversation(db, conversation_id)

    if conversation is None:
        raise ValueError("Conversation does not exist")

    run = Run(
        conversation_id=conversation_id,
        user_request=user_request.strip(),
        status="QUEUED",
    )

    db.add(run)
    db.commit()
    db.refresh(run)

    return run


def get_run(
    db: Session,
    run_id: uuid.UUID,
) -> Run | None:
    """
    Retrieve a workflow run by ID.
    """

    return db.get(Run, run_id)


def list_runs(
    db: Session,
    conversation_id: uuid.UUID,
) -> list[Run]:
    """
    Retrieve runs belonging to a conversation.
    """

    statement = (
        select(Run)
        .where(Run.conversation_id == conversation_id)
        .order_by(Run.created_at.desc())
    )

    return list(db.scalars(statement).all())


def update_run_status(
    db: Session,
    run_id: uuid.UUID,
    status: str,
    final_response: str | None = None,
    error_message: str | None = None,
) -> Run:
    """
    Update workflow execution status.
    """

    valid_statuses = {
        "QUEUED",
        "RUNNING",
        "WAITING_APPROVAL",
        "COMPLETED",
        "FAILED",
        "REJECTED",
    }

    if status not in valid_statuses:
        raise ValueError(f"Invalid run status: {status}")

    run = get_run(db, run_id)

    if run is None:
        raise ValueError("Run does not exist")

    run.status = status

    if status == "RUNNING" and run.started_at is None:
        run.started_at = datetime.now(timezone.utc)

    if status in {"COMPLETED", "FAILED", "REJECTED"}:
        run.completed_at = datetime.now(timezone.utc)

    if final_response is not None:
        run.final_response = final_response

    if error_message is not None:
        run.error_message = error_message

    db.commit()
    db.refresh(run)

    return run

def create_agent_execution(
    db: Session,
    run_id: uuid.UUID,
    agent_name: str,
    input_summary: str,
) -> AgentExecution:
    """
    Record the start of a specialist agent execution.
    """

    if not agent_name.strip():
        raise ValueError("Agent name cannot be empty")

    if get_run(db, run_id) is None:
        raise ValueError("Run does not exist")

    execution = AgentExecution(
        run_id=run_id,
        agent_name=agent_name.strip(),
        input_summary=input_summary,
        status="RUNNING",
    )

    db.add(execution)
    db.commit()
    db.refresh(execution)

    return execution


def complete_agent_execution(
    db: Session,
    execution_id: uuid.UUID,
    output_summary: str,
    status: str = "COMPLETED",
) -> AgentExecution:
    """
    Mark an agent execution as completed or failed.
    """

    if status not in {"COMPLETED", "FAILED"}:
        raise ValueError("Invalid agent execution status")

    execution = db.get(AgentExecution, execution_id)

    if execution is None:
        raise ValueError("Agent execution does not exist")

    execution.status = status
    execution.output_summary = output_summary
    execution.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(execution)

    return execution


def list_agent_executions(
    db: Session,
    run_id: uuid.UUID,
) -> list[AgentExecution]:
    """
    Retrieve execution records for a workflow run.
    """

    statement = (
        select(AgentExecution)
        .where(AgentExecution.run_id == run_id)
        .order_by(AgentExecution.started_at.asc())
    )

    return list(db.scalars(statement).all())

def create_approval_request(
    db: Session,
    run_id: uuid.UUID,
    action_name: str,
    action_payload: dict,
) -> ApprovalRequest:
    """
    Create a pending approval request.
    """

    if not action_name.strip():
        raise ValueError("Action name cannot be empty")

    if get_run(db, run_id) is None:
        raise ValueError("Run does not exist")

    approval = ApprovalRequest(
        run_id=run_id,
        action_name=action_name.strip(),
        action_payload=action_payload,
        status="PENDING",
    )

    db.add(approval)
    db.commit()
    db.refresh(approval)

    return approval


def get_approval_request(
    db: Session,
    approval_id: uuid.UUID,
) -> ApprovalRequest | None:
    """
    Retrieve an approval request by ID.
    """

    return db.get(ApprovalRequest, approval_id)


def list_pending_approvals(
    db: Session,
) -> list:
    """
    Retrieve all pending approval requests.
    """

    statement = (
        select(ApprovalRequest)
        .where(ApprovalRequest.status == "PENDING")
        .order_by(ApprovalRequest.created_at.asc())
    )

    return list(db.scalars(statement).all())


def decide_approval(
    db: Session,
    approval_id: uuid.UUID,
    approved: bool,
) -> ApprovalRequest:
    """
    Approve or reject a pending request.
    """

    approval = get_approval_request(db, approval_id)

    if approval is None:
        raise ValueError("Approval request does not exist")

    if approval.status != "PENDING":
        raise ValueError("Approval request already decided")

    approval.status = "APPROVED" if approved else "REJECTED"
    approval.decided_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(approval)

    return approval


def create_report(
    db: Session,
    title: str,
    content: str,
) -> Report:
    """
    Create and persist a report.
    """

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Report title cannot be empty")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Report content cannot be empty")

    if len(title) > 200:
        raise ValueError("Report title exceeds 200 characters")

    if len(content) > 50000:
        raise ValueError("Report content exceeds 50000 characters")

    report = Report(
        title=title.strip(),
        content=content,
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return report


def get_report(
    db: Session,
    report_id: uuid.UUID,
) -> Report | None:
    """
    Retrieve a report by UUID.
    """

    return db.get(Report, report_id)


def list_reports_db(
    db: Session,
) -> list[Report]:
    """
    Retrieve saved reports, newest first.
    """

    statement = (
        select(Report)
        .order_by(Report.created_at.desc())
    )

    return list(db.scalars(statement).all())