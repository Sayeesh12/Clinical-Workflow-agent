import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver

from app.core.config import settings

_conn = sqlite3.connect(
    settings.checkpoint_db_path,
    check_same_thread=False,
)
checkpointer = SqliteSaver(_conn)
