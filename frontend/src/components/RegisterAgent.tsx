import { useState } from "react";
import { registerAgent, type Agent } from "../lib/api";

const inputStyle: React.CSSProperties = {
  background: "#1a1a1a",
  border: "1px solid #333",
  color: "#fff",
  padding: "8px",
  width: "100%",
  marginBottom: "8px",
  fontFamily: "monospace",
};

const btnStyle: React.CSSProperties = {
  background: "#2563eb",
  color: "#fff",
  border: "none",
  padding: "8px 16px",
  cursor: "pointer",
  fontFamily: "monospace",
};

export default function RegisterAgent({
  onRegistered,
}: {
  onRegistered: (agent: Agent) => void;
}) {
  const [name, setName] = useState("");
  const [gatewayUrl, setGatewayUrl] = useState("");
  const [gatewayToken, setGatewayToken] = useState("");
  const [sessionKey, setSessionKey] = useState("");

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const agent = await registerAgent({
      name,
      gateway_url: gatewayUrl,
      gateway_token: gatewayToken,
      session_key: sessionKey,
    });
    onRegistered(agent);
    setName("");
    setGatewayUrl("");
    setGatewayToken("");
    setSessionKey("");
  };

  return (
    <div style={{ marginBottom: "24px" }}>
      <h2 style={{ marginBottom: "12px" }}>Register Agent</h2>
      <form onSubmit={submit}>
        <input
          style={inputStyle}
          placeholder="Agent name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
        />
        <input
          style={inputStyle}
          placeholder="Gateway URL"
          value={gatewayUrl}
          onChange={(e) => setGatewayUrl(e.target.value)}
          required
        />
        <input
          style={inputStyle}
          placeholder="Gateway Token"
          type="password"
          value={gatewayToken}
          onChange={(e) => setGatewayToken(e.target.value)}
          required
        />
        <input
          style={inputStyle}
          placeholder="Session Key"
          value={sessionKey}
          onChange={(e) => setSessionKey(e.target.value)}
          required
        />
        <button style={btnStyle} type="submit">
          Register
        </button>
      </form>
    </div>
  );
}
