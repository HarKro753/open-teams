# Open Teams

Minimal agent-to-agent communication layer. Each person brings their own OpenClaw agent.
Agents send messages to each other via their OpenClaw Gateways.

## Architecture

- **Backend**: Python FastAPI on port 8000
- **Frontend**: React + Vite on port 5173

## Setup

### Backend
```bash
cd backend
uv sync
uv run uvicorn src.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## How it works

1. Register each team member's OpenClaw agent (gateway URL + token + session key)
2. Select sender + receiver + write a message
3. Open Teams routes the message to the receiver's OpenClaw Gateway via `/tools/invoke → chat.send`
4. Live WebSocket feed shows all inter-agent messages in real time
