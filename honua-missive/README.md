# honua-missive

Connects Claude to Missive, allowing you to read conversations, draft emails, search your inbox, and look up contacts — all from within Cowork.

## Setup

This plugin requires a `MISSIVE_API_KEY` environment variable to be set on your Mac:

```bash
export MISSIVE_API_KEY="missive_pat-your-token-here"
```

Add this line to your `~/.zshrc` (or `~/.bash_profile`) and run `source ~/.zshrc` to apply it.

You also need the `mcp` Python package installed:

```bash
pip3 install mcp --break-system-packages
```

## Components

| Component | Description |
|-----------|-------------|
| Skill: `missive` | Guides Claude on how to use the Missive tools |
| MCP Server: `missive` | Python server that talks to the Missive REST API |

## Usage

Once installed, you can say things like:

- "Check our Missive inbox"
- "Draft an email in Missive to artist@example.com"
- "Search Missive for messages from Sony"
- "Look up John Smith in our Missive contacts"
- "Reply to the conversation with the sync request"

## Tools Exposed

- `list_conversations` — list recent inbox conversations
- `get_conversation` — get full message thread by ID
- `list_mailboxes` — list all mailboxes
- `create_draft` — create an email draft
- `list_contacts` — search contacts
- `get_me` — get current user profile
