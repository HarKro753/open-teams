const BASE = (import.meta.env.VITE_API_URL as string) || "http://localhost:8000";

export interface Agent {
  id: string;
  name: string;
  gateway_url: string;
  session_key: string;
  created_at: string;
}

export interface AgentRegister {
  name: string;
  gateway_url: string;
  gateway_token: string;
  session_key: string;
}

export interface MessageOut {
  id: string;
  from_agent_id: string;
  to_agent_id: string;
  from_agent_name: string;
  to_agent_name: string;
  content: string;
  delivered: boolean;
  created_at: string;
}

export async function listAgents(): Promise<Agent[]> {
  const r = await fetch(`${BASE}/agents/`);
  return r.json();
}

export async function registerAgent(data: AgentRegister): Promise<Agent> {
  const r = await fetch(`${BASE}/agents/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  return r.json();
}

export async function sendMessage(data: {
  from_agent_id: string;
  to_agent_id: string;
  content: string;
}): Promise<MessageOut> {
  const r = await fetch(`${BASE}/messages/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  return r.json();
}

export async function listMessages(): Promise<MessageOut[]> {
  const r = await fetch(`${BASE}/messages/`);
  return r.json();
}
