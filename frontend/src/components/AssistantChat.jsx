import { useEffect, useRef, useState } from "react";
import { assistantChat } from "../api";
import "./assistant.css";

export default function AssistantChat() {
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  async function send(e) {
    e.preventDefault();
    const content = text.trim();
    if (!content || busy) return;
    const next = [...messages, { role: "user", content }];
    setMessages(next);
    setText("");
    setBusy(true);
    try {
      const data = await assistantChat(next);
      setMessages([...next, { role: "assistant", content: data.reply }]);
    } catch {
      setMessages([
        ...next,
        { role: "assistant", content: "Sorry, something went wrong. Please try again, or send an enquiry." },
      ]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="assistant-chat">
      <div className="assistant-log">
        {messages.map((m, i) => (
          <div key={i} className={`assistant-bubble ${m.role}`}>
            {m.content}
          </div>
        ))}
        {busy && <div className="assistant-bubble assistant">...</div>}
        <div ref={endRef} />
      </div>
      <form className="assistant-form" onSubmit={send}>
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Ask about any tour or trip..."
          maxLength={1000}
          aria-label="Message the assistant"
        />
        <button type="submit" disabled={busy}>Send</button>
      </form>
    </div>
  );
}
