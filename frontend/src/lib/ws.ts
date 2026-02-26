export function connectWS(onMessage: (msg: unknown) => void): () => void {
  const ws = new WebSocket("ws://localhost:8000/ws");
  ws.onmessage = (e) => onMessage(JSON.parse(e.data));
  return () => ws.close();
}
