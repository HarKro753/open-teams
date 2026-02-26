import type { Agent } from "../lib/api";

export default function AgentList({ agents }: { agents: Agent[] }) {
  if (agents.length === 0) {
    return (
      <div style={{ marginBottom: "24px" }}>
        <h2 style={{ marginBottom: "12px" }}>Agents</h2>
        <p style={{ color: "#666" }}>No agents registered yet.</p>
      </div>
    );
  }

  return (
    <div style={{ marginBottom: "24px" }}>
      <h2 style={{ marginBottom: "12px" }}>Agents</h2>
      <table
        style={{
          width: "100%",
          borderCollapse: "collapse",
          fontFamily: "monospace",
        }}
      >
        <thead>
          <tr style={{ borderBottom: "1px solid #333" }}>
            <th style={{ textAlign: "left", padding: "6px" }}>Name</th>
            <th style={{ textAlign: "left", padding: "6px" }}>Gateway</th>
            <th style={{ textAlign: "left", padding: "6px" }}>Session Key</th>
          </tr>
        </thead>
        <tbody>
          {agents.map((a) => (
            <tr key={a.id} style={{ borderBottom: "1px solid #1a1a1a" }}>
              <td style={{ padding: "6px" }}>{a.name}</td>
              <td style={{ padding: "6px", color: "#888" }}>
                {a.gateway_url}
              </td>
              <td style={{ padding: "6px", color: "#888" }}>
                {a.session_key}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
