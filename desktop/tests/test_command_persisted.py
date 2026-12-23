"""Slash-command turns must be persisted to chat history.

Bug: /api/command returned a reply via the DOM (addMsg) but never persisted
the turn in chat_messages. After loadEngagements() -> restoreChatHistory()
replaced the transcript from /chat/history, the command reply vanished as if
the prompt had never been entered.

The test saves and restores the active-engagement pointer so it is
order-independent (other tests rely on there being no active engagement).
"""
import sqlite3

from server.orchestration import Orchestrator
from core import store
from core.config import settings


def _clear_active_user(user_id: str) -> None:
    try:
        con = sqlite3.connect(settings.db_path)
        con.execute("delete from active_engagement where user_id = ?", (user_id,))
        con.commit()
        con.close()
    except Exception:
        pass


def test_handle_command_persists_turn():
    store.init_db()
    prev = store.get_active_engagement("local")
    orch = Orchestrator()
    eng = store.create_engagement("CmdPersist Client", "CmdPersist Engagement", "")
    store.set_active_engagement("local", eng["id"])
    try:
        orch._handle_command_inner = lambda text: "persisted reply"
        reply = orch.handle_command("/dummy")
        assert reply == "persisted reply"
        turns = store.get_chat_history(eng["id"], limit=10)
        assert len(turns) >= 2, turns
        last_two = turns[-2:]
        assert [t["role"] for t in last_two] == ["user", "assistant"]
        assert last_two[0]["content"].strip() == "/dummy"
        assert last_two[1]["content"] == "persisted reply"
    finally:
        # restore previous active state so no other test is affected
        if prev:
            store.set_active_engagement("local", prev["id"])
        else:
            _clear_active_user("local")