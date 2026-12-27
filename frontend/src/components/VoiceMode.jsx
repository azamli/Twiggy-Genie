import { useEffect, useRef, useState } from "react";

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

// Hands-free loop: listen, ask Genie, speak the answer, listen again.
export default function VoiceMode({ send, onClose, children }) {
  const [state, setState] = useState(Recognition ? "Listening" : "Voice works in Chrome or Edge");
  const [heard, setHeard] = useState("");
  const open = useRef(true);
  const rec = useRef(null);
  const sendRef = useRef(send);
  sendRef.current = send;

  const listen = () => {
    if (!open.current || !Recognition) return;
    window.speechSynthesis.cancel();
    rec.current?.abort();
    const r = new Recognition();
    rec.current = r;
    r.lang = "en-IN";
    let said = "";
    r.onresult = (e) => { said = e.results[0][0].transcript; setHeard(said); };
    r.onerror = (e) => e.error !== "aborted" && setState(`Microphone: ${e.error}`);
    r.onend = async () => {
      if (!open.current || rec.current !== r) return;
      if (!said) return setState("Tap the circle to speak");
      setState("Thinking");
      const reply = await sendRef.current(said);
      if (!open.current) return;
      setState("Speaking");
      const voice = new SpeechSynthesisUtterance((reply || "Please try again").replaceAll("₹", "rupees "));
      voice.lang = "en-IN";
      voice.onend = listen;
      window.speechSynthesis.speak(voice);
    };
    setState("Listening");
    r.start();
  };

  useEffect(() => {
    open.current = true;
    listen();
    return () => { open.current = false; rec.current?.abort(); window.speechSynthesis.cancel(); };
  }, []);

  return (
    <div className="voice" role="dialog" aria-label="Voice chat">
      <button className="close" onClick={onClose}>✕ Close</button>
      <h2>Voice chat</h2>
      <button className={`orb ${state}`} aria-label="Speak" disabled={state === "Thinking"} onClick={listen}>
        {[0, 1, 2, 3, 4].map((i) => <i key={i} style={{ animationDelay: `${i * 0.12}s` }} />)}
      </button>
      <p aria-live="polite">{state}</p>
      <p>{heard}</p>
      {children}
    </div>
  );
}
