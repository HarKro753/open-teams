import asyncio
import json
from typing import Any

import websockets
from websockets.exceptions import ConnectionClosed


class GatewaySubscription:
    """Maintains a persistent WebSocket to an OpenClaw Gateway and
    broadcasts agent responses to Open Teams."""

    def __init__(
        self,
        agent_id: str,
        gateway_url: str,
        gateway_token: str,
        on_message: Any,  # async callable(agent_id, session_key, content)
    ) -> None:
        self.agent_id = agent_id
        self.gateway_url = gateway_url
        self.gateway_token = gateway_token
        self.on_message = on_message
        self._task: asyncio.Task | None = None

    def start(self) -> None:
        self._task = asyncio.create_task(self._run())

    def stop(self) -> None:
        if self._task:
            self._task.cancel()

    def _ws_url(self) -> str:
        url = self.gateway_url.rstrip("/")
        url = url.replace("http://", "ws://").replace("https://", "wss://")
        return url

    async def _run(self) -> None:
        while True:
            try:
                async with websockets.connect(self._ws_url()) as ws:
                    # Wait for challenge
                    raw = await asyncio.wait_for(ws.recv(), timeout=10)
                    msg = json.loads(raw)
                    if msg.get("event") != "connect.challenge":
                        await asyncio.sleep(5)
                        continue
                    nonce = msg["data"]["challenge"]

                    # Respond to challenge
                    await ws.send(
                        json.dumps(
                            {
                                "id": "1",
                                "method": "connect",
                                "params": {
                                    "role": "operator",
                                    "scopes": ["operator.admin"],
                                    "challenge": nonce,
                                    "token": self.gateway_token,
                                },
                            }
                        )
                    )

                    # Wait for connect confirmation
                    await asyncio.wait_for(ws.recv(), timeout=10)

                    # Subscribe to message events
                    await ws.send(
                        json.dumps(
                            {
                                "id": "2",
                                "method": "events.subscribe",
                                "params": {"events": ["message.completed"]},
                            }
                        )
                    )

                    # Listen
                    async for raw_event in ws:
                        event = json.loads(raw_event)
                        if event.get("event") == "message.completed":
                            data = event.get("data", {})
                            content = data.get("content") or data.get("text", "")
                            session_key = data.get("session_key", "")
                            if content:
                                await self.on_message(
                                    self.agent_id, session_key, content
                                )

            except (ConnectionClosed, OSError, asyncio.TimeoutError):
                await asyncio.sleep(5)  # reconnect after 5s
            except asyncio.CancelledError:
                return
