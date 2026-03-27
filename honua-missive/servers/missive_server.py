#!/usr/bin/env python3
"""Missive MCP Server — connects Claude to the Missive email/inbox API."""

import os
import json
import urllib.request
import urllib.parse
import urllib.error
from mcp.server.fastmcp import FastMCP

API_KEY = os.environ.get("MISSIVE_API_KEY", "")
BASE_URL = "https://public.missiveapp.com/v1"

mcp = FastMCP("missive")


def _request(method: str, path: str, params: dict = None, body: dict = None) -> dict:
    url = f"{BASE_URL}{path}"
    if params:
        url += "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})

    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {API_KEY}")
    req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        raise RuntimeError(f"Missive API error {e.code}: {error_body}")


@mcp.tool()
def list_conversations(limit: int = 20, search: str = None) -> str:
    """List recent conversations from the Missive inbox. Optionally filter by a search query."""
    params = {"limit": limit}
    if search:
        params["search"] = search
    result = _request("GET", "/conversations", params=params)
    conversations = result.get("conversations", [])
    summary = []
    for c in conversations:
        summary.append({
            "id": c.get("id"),
            "subject": c.get("subject", "(no subject)"),
            "latest_message_at": c.get("latest_message_at"),
            "assignees": [a.get("name") for a in c.get("assignees", [])],
            "authors": [a.get("name") for a in c.get("authors", [])],
        })
    return json.dumps(summary, indent=2)


@mcp.tool()
def get_conversation(conversation_id: str) -> str:
    """Get the full details and messages of a specific conversation by ID."""
    result = _request("GET", f"/conversations/{conversation_id}")
    return json.dumps(result, indent=2)


@mcp.tool()
def list_mailboxes() -> str:
    """List all mailboxes available in the Missive organization."""
    result = _request("GET", "/mailboxes")
    mailboxes = result.get("mailboxes", [])
    summary = [{"id": m.get("id"), "label": m.get("label"), "email": m.get("email")} for m in mailboxes]
    return json.dumps(summary, indent=2)


@mcp.tool()
def create_draft(
    to: str,
    subject: str,
    body: str,
    from_email: str = None,
    conversation_id: str = None,
) -> str:
    """
    Create an email draft in Missive.

    Args:
        to: Comma-separated list of recipient email addresses.
        subject: Email subject line.
        body: Email body (plain text or HTML).
        from_email: (Optional) Sender email address to use.
        conversation_id: (Optional) If replying, provide the conversation ID.
    """
    to_fields = [{"address": addr.strip()} for addr in to.split(",")]

    draft_payload: dict = {
        "subject": subject,
        "body": body,
        "to_fields": to_fields,
    }

    if from_email:
        draft_payload["from_field"] = {"address": from_email}

    if conversation_id:
        draft_payload["conversation"] = conversation_id

    result = _request("POST", "/drafts", body={"drafts": draft_payload})
    return json.dumps(result, indent=2)


@mcp.tool()
def list_contacts(search: str = None, limit: int = 20) -> str:
    """Search or list contacts in Missive."""
    params = {"limit": limit}
    if search:
        params["search"] = search
    result = _request("GET", "/contacts", params=params)
    contacts = result.get("contacts", [])
    summary = [
        {
            "id": c.get("id"),
            "name": c.get("name"),
            "emails": [e.get("address") for e in c.get("emails", [])],
        }
        for c in contacts
    ]
    return json.dumps(summary, indent=2)


@mcp.tool()
def get_me() -> str:
    """Get the current authenticated Missive user's profile."""
    result = _request("GET", "/users/me")
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    mcp.run()
