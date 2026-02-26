export function connectWS(onMessage: (msg: unknown) => void): () => void {
  const apiUrl = (import.meta.env.VITE_API_URL as string) || "http://localhost:8000";
  const wsUrl = apiUrl.replace(/^http/, "ws") + "/ws";
  const ws = new WebSocket(wsUrl);
  ws.onmessage = (e) => onMessage(JSON.parse(e.data));
  return () => ws.close();
}
