---
name: missive
description: >
  This skill should be used when the user asks to "check our Missive inbox",
  "draft an email in Missive", "search Missive for messages", "look up a contact
  in Missive", "reply to a conversation in Missive", or any task involving
  reading, writing, or managing email through Missive.
metadata:
  version: "0.1.0"
---

## Available Tools

Use the Missive MCP tools to interact with the inbox:

- **list_conversations** — fetch recent conversations; accepts an optional `search` string to filter
- **get_conversation** — retrieve full message thread for a given conversation ID
- **list_mailboxes** — show all mailboxes in the organization
- **create_draft** — compose a new email draft; required fields are `to`, `subject`, and `body`; optionally pass `from_email` or a `conversation_id` when replying
- **list_contacts** — search the contact list by name or email
- **get_me** — fetch the current authenticated user's profile

## Workflow Guidelines

When the user asks to **check the inbox**, call `list_conversations` and present a clean summary (subject, sender, timestamp). Offer to open any specific thread.

When the user asks to **draft or send an email**, gather the recipient, subject, and body before calling `create_draft`. Confirm the draft content with the user before creating it. Never send without confirmation.

When the user asks to **search**, pass their query directly to `list_conversations` via the `search` parameter.

When the user asks to **reply** to a specific conversation, first call `get_conversation` to retrieve context, then call `create_draft` with the `conversation_id` set.

Always present results in plain language — avoid dumping raw JSON at the user unless they ask for it.
