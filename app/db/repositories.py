import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Conversation
from datetime import datetime, timezone

from app.db.models import Run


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