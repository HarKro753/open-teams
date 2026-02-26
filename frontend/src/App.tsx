import { useEffect, useState } from "react";
import {
  listAgents,
  listMessages,
  type Agent,
  type MessageOut,
} from "./lib/api";
import { connectWS } from "./lib/ws";
import RegisterAgent from "./components/RegisterAgent";
import AgentList from "./components/AgentList";
import MessageFeed from "./components/MessageFeed";

export default function App() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [messages, setMessages] = useState<MessageOut[]>([]);

  useEffect(() => {
    listAgents().then(setAgents);
    listMessages().then(setMessages);
  }, []);

  useEffect(() => {
    const close = connectWS((msg) => {
      setMessages((prev) => [msg as MessageOut, ...prev]);
    });
    return close;
  }, []);

  return (
    <div style={{ maxWidth: "700px", margin: "0 auto" }}>
      <h1 style={{ marginBottom: "24px", borderBottom: "1px solid #333", paddingBottom: "12px" }}>
        Open Teams
      </h1>

      <RegisterAgent
        onRegistered={(agent) => setAgents((prev) => [agent, ...prev])}
      />

      <AgentList agents={agents} />

      <MessageFeed
        agents={agents}
        messages={messages}
        onSent={() => {
          // Messages come via WebSocket, no need to manually add
        }}
      />
    </div>
  );
}
