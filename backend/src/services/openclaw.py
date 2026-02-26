from typing import Any

import httpx


class OpenClawClient:
    def __init__(self, gateway_url: str, token: str) -> None:
        self.base_url = gateway_url.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

    async def invoke(self, tool: str, args: dict[str, Any]) -> Any:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/tools/invoke",
                json={"tool": tool, "args": args},
                headers=self.headers,
                timeout=30.0,
            )
            resp.raise_for_status()
            return resp.json()

    async def send_message(self, session_key: str, message: str) -> None:
        await self.invoke(
            "chat.send",
            {"session_key": session_key, "message": message, "role": "user"},
        )

    async def health(self) -> dict[str, Any]:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/health",
                headers=self.headers,
                timeout=10.0,
            )
            resp.raise_for_status()
            return resp.json()
