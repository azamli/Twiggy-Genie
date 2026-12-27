import { useEffect, useRef, useState } from "react";
import { chat } from "../api.js";
import VoiceMode from "../components/VoiceMode.jsx";

let saved = []; // keeps the conversation while you visit other pages
let lastAsk = 0;

export default function Chat({ onChange, onDishes, ask }) {
  const [text, setText] = useState("");
  const [log, setLog] = useState(saved);
  const [busy, setBusy] = useState(false);
  const [voice, setVoice] = useState(false);
  const [error, setError] = useState("");
  const end = useRef(null);
  const push = (item) => setLog((l) => (saved = [...l, item]));

  useEffect(() => { end.current?.scrollIntoView({ block: "nearest" }); }, [log]);

  const send = async (message) => {
    if (!message.trim() || busy) return "";
    push({ type: "me", text: message });
    setText("");
    setError("");
    setBusy(true);
    let answer = "";
    try {
      await chat(message, (ev) => {
        if (ev.type === "usage") return;
        if (ev.type === "reply" || ev.type === "error") answer = ev.text = ev.text.replaceAll("**", "");
        if (ev.type === "dishes") return onDishes({ items: ev.items, title: message });
        push(ev);
        onChange();
      });
    } catch (err) { answer = err.message; push({ type: "error", text: answer }); }
    setBusy(false);
    onChange();
    return answer;
  };

  useEffect(() => {
    if (ask && ask.id !== lastAsk) { lastAsk = ask.id; send(ask.text); }
  }, [ask]);

  return (
    <section className="card chat">
      <div className="row">
        <h2 style={{ flex: 1 }}>Genie</h2>
      </div>
      <div className="log" aria-live="polite">
        {!log.length && <p>Try: “vegetarian food under 300 without peanuts”</p>}
        {log.map((m, i) => {
          if (m.type === "dishes") return null;
          if (m.type === "tool") return <div key={i} className="trace">🔧 {m.name.replaceAll("_", " ")}</div>;
          return <div key={i} className={`msg ${m.type === "me" ? "me" : ""} ${m.type === "error" ? "error" : ""}`}>{m.text}</div>;
        })}
        {busy && <div className="trace">Genie is thinking…</div>}
        <div ref={end} />
      </div>
      <p className="error" role="alert">{error}</p>
      <form className="row ask" onSubmit={(e) => { e.preventDefault(); send(text); }}>
        <input aria-label="Message Genie" placeholder="Ask Genie anything" value={text} onChange={(e) => setText(e.target.value)} />
        <button type="button" aria-label="Start voice chat" onClick={() => setVoice(true)}>🎤</button>
        <button disabled={busy}>Send</button>
      </form>
      {voice && (
        <VoiceMode send={send} onClose={() => setVoice(false)}>
          <p className="error">{error}</p>
        </VoiceMode>
      )}
    </section>
  );
}
