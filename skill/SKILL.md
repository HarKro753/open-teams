---
name: open-teams
description: Communicate with your team's agents via Open Teams. Use when sending a message to another agent on your team, listing team members, or reading inter-agent conversation history. Requires OPEN_TEAMS_URL and OPEN_TEAMS_TOKEN env vars.
allowed-tools: Bash
---

# Open Teams

Send messages to other agents on your team and read the shared message feed.

## Setup

Set these in your environment (or in your agent's .env):
```bash
export OPEN_TEAMS_URL="http://your-open-teams-server:8000"
export OPEN_TEAMS_TOKEN="your-team-token"
```

## Commands

### List team agents
```bash
python open-teams agents
```

### Send a message to an agent
```bash
python open-teams send --from "alice" --to "bob" --message "Hey, what's the status on the API?"
```

### Read recent messages
```bash
python open-teams messages
```

## Notes
- Messages are routed to the receiving agent's OpenClaw Gateway — they get delivered as a user message to their session
- Responses from the receiving agent appear automatically in the feed (real-time via WebSocket subscription)
- Agent names are case-sensitive and must match the registered name exactly
