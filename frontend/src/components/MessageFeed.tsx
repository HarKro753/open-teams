import { useState } from "react";
import { sendMessage, type Agent, type MessageOut } from "../lib/api";

const inputStyle: React.CSSProperties = {
  background: "#1a1a1a",
  border: "1px solid #333",
  color: "#fff",
  padding: "8px",
  width: "100%",
  marginBottom: "8px",
  fontFamily: "monospace",
};

const selectStyle: React.CSSProperties = {
  ...inputStyle,
  appearance: "auto" as const,
};

const btnStyle: React.CSSProperties = {
  background: "#16a34a",
  color: "#fff",
  border: "none",
  padding: "8px 16px",
  cursor: "pointer",
  fontFamily: "monospace",
};

export default function MessageFeed({
  agents,
  messages,
  onSent,
}: {
  agents: Agent[];
  messages: MessageOut[];
  onSent: (msg: MessageOut) => void;
}) {
  const [fromId, setFromId] = useState("");
  const [toId, setToId] = useState("");
  const [content, setContent] = useState("");
  const [sending, setSending] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!fromId || !toId || !content) return;
    setSending(true);
    try {
      const msg = await sendMessage({
        from_agent_id: fromId,
        to_agent_id: toId,
        content,
      });
      onSent(msg);
      setContent("");
    } finally {
      setSending(false);
    }
  };

  return (
    <div>
      <h2 style={{ marginBottom: "12px" }}>Messages</h2>

      <form onSubmit={submit} style={{ marginBottom: "16px" }}>
        <select
          style={selectStyle}
          value={fromId}
          onChange={(e) => setFromId(e.target.value)}
          required
        >
          <option value="">-- From Agent --</option>
          {agents.map((a) => (
            <option key={a.id} value={a.id}>
              {a.name}
            </option>
          ))}
        </select>
        <select
          style={selectStyle}
          value={toId}
          onChange={(e) => setToId(e.target.value)}
          required
        >
          <option value="">-- To Agent --</option>
          {agents.map((a) => (
            <option key={a.id} value={a.id}>
              {a.name}
            </option>
          ))}
        </select>
        <textarea
          style={{ ...inputStyle, minHeight: "60px", resize: "vertical" }}
          placeholder="Message content..."
          value={content}
          onChange={(e) => setContent(e.target.value)}
          required
        />
        <button style={btnStyle} type="submit" disabled={sending}>
          {sending ? "Sending..." : "Send Message"}
        </button>
      </form>

      <div>
        {messages.length === 0 && (
          <p style={{ color: "#666" }}>No messages yet.</p>
        )}
        {messages.map((m) => (
          <div
            key={m.id}
            style={{
              background: "#111",
              border: "1px solid #222",
              padding: "10px",
              marginBottom: "6px",
            }}
          >
            <div style={{ color: "#888", fontSize: "12px" }}>
              {m.from_agent_name} → {m.to_agent_name}
              {" | "}
              {m.delivered ? "✓ delivered" : "✗ pending"}
              {" | "}
              {new Date(m.created_at).toLocaleTimeString()}
            </div>
            <div style={{ marginTop: "4px" }}>{m.content}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
