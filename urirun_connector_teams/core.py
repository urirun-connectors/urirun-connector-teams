"""Microsoft Teams Workflow/Incoming Webhook connector for urirun."""

from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import urirun

CONNECTOR_ID = "teams"
conn = urirun.connector(CONNECTOR_ID, scheme="teams")


@conn.handler("message/command/send", isolated=True, external=True, meta={"label": "Send Microsoft Teams message"})
def send_message(title: str, text: str, timeout_seconds: float = 10.0) -> dict[str, Any]:
    """Send a MessageCard-compatible payload to a configured Teams webhook."""
    webhook = os.environ.get("TEAMS_WEBHOOK_URL", "").strip()
    if not webhook:
        return urirun.fail("TEAMS_WEBHOOK_URL is not configured", connector=CONNECTOR_ID)
    if not title.strip() or not text.strip():
        return urirun.fail("title and text are required", connector=CONNECTOR_ID)
    payload = {
        "@type": "MessageCard",
        "@context": "https://schema.org/extensions",
        "summary": title,
        "title": title,
        "text": text,
    }
    request = Request(
        webhook,
        data=json.dumps(payload).encode("utf-8"),
        headers={"content-type": "application/json", "user-agent": "urirun-connector-teams/0.1"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=max(0.1, min(float(timeout_seconds), 30.0))) as response:
            body = response.read(4096).decode("utf-8", errors="replace")
            return urirun.ok(connector=CONNECTOR_ID, delivered=True, status=response.status, response=body)
    except HTTPError as exc:
        return urirun.fail("Teams webhook rejected the message", connector=CONNECTOR_ID, status=exc.code)
    except (URLError, TimeoutError, ValueError) as exc:
        return urirun.fail("Teams webhook is unavailable", connector=CONNECTOR_ID, error_type=type(exc).__name__)


@conn.handler("doctor/query/report", isolated=True, meta={"label": "Teams connector readiness"})
def doctor() -> dict[str, Any]:
    return urirun.ok(connector=CONNECTOR_ID, configured=bool(os.environ.get("TEAMS_WEBHOOK_URL")), status="ready")


def bindings() -> dict[str, Any]:
    return conn.bindings()


def urirun_bindings() -> dict[str, Any]:
    return bindings()


def manifest() -> dict[str, Any]:
    return conn.manifest(urirun.load_manifest(__package__))


def main(argv: list[str] | None = None) -> int:
    return conn.cli(argv, manifest_prose=urirun.load_manifest(__package__))


if __name__ == "__main__":
    raise SystemExit(main())
