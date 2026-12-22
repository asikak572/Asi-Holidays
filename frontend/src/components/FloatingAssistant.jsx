import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import AssistantChat from "./AssistantChat";
import chatbotIcon from "./chatbot-icon.png";
import "./assistant.css";

export default function FloatingAssistant() {
  const [open, setOpen] = useState(false);
  const { hash } = useLocation();

  // The header's "Plan with AI" link points to #ask-asi, which opens this chat
  useEffect(() => {
    if (hash === "#ask-asi") setOpen(true);
  }, [hash]);

  return (
    <div className="assistant-float">
      {open && (
        <div className="assistant-panel" role="dialog" aria-label="Ask ASI">
          <div className="assistant-panel-head">
            <span>Ask ASI</span>
            <button type="button" onClick={() => setOpen(false)} aria-label="Close Ask ASI">×</button>
          </div>
          <AssistantChat />
        </div>
      )}
      <button
        type="button"
        className="assistant-launcher"
        onClick={() => setOpen((o) => !o)}
        aria-label={open ? "Close chat" : "Open Ask ASI"}
        aria-expanded={open}
      >
        <img src={chatbotIcon} alt="" />
      </button>
    </div>
  );
}
