from langgraph.checkpoint.postgres import PostgresSaver

from app.core.config import settings


def get_checkpoint_db_url() -> str:
    """
    Convert SQLAlchemy PostgreSQL URL
    into a Psycopg-compatible connection string.
    """

    return settings.DATABASE_URL.replace(
        "postgresql+psycopg://",
        "postgresql://",
        1,
    )


def initialize_checkpointer() -> None:
    """
    Initialize LangGraph PostgreSQL checkpoint tables.
    """

    db_url = get_checkpoint_db_url()

    with PostgresSaver.from_conn_string(db_url) as checkpointer:
        checkpointer.setup()
