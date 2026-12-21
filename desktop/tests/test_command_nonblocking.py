"""Regression test for the /api/command event-loop blocking bug.

Before the fix, server/app.py's async command handler called
orch.handle_command() synchronously, blocking the FastAPI event loop for the
full report-generation duration (~minutes on CPU). Polls to /api/report/progress
stalled during that time.

This test asserts that a slow /api/command does not block a parallel GET.
"""
import threading
import time

from fastapi.testclient import TestClient


def test_command_does_not_block_event_loop(monkeypatch):
    from server.app import app as server_app
    from server import app as app_module

    def slow_handle(text):
        time.sleep(1.0)
        return "slow done"

    monkeypatch.setattr(app_module.orch, "handle_command", slow_handle)

    with TestClient(server_app) as client:
        result = {}

        def run_cmd():
            r = client.post("/api/command", json={"text": "/slow"})
            result["status"] = r.status_code
            result["text"] = r.json().get("text")

        t = threading.Thread(target=run_cmd)
        t.start()
        time.sleep(0.25)  # let the command start

        t0 = time.time()
        r = client.get("/api/report/progress")
        dt = time.time() - t0

        t.join()

        assert r.status_code == 200
        assert dt < 0.5, f"/api/report/progress blocked for {dt:.2f}s while /api/command was running"
        assert result.get("status") == 200