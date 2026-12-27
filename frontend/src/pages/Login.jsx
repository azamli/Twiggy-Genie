import { useState } from "react";
import { api, token } from "../api.js";

export default function Login({ start, onBack, onDone }) {
  const [signup, setSignup] = useState(start === "signup");
  const [f, setF] = useState({ email: "", password: "", city: "Bengaluru", diet: "veg" });
  const [error, setError] = useState("");
  const field = (k) => ({ value: f[k], onChange: (e) => setF({ ...f, [k]: e.target.value }) });
  const submit = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post(`/auth/${signup ? "signup" : "login"}`, f);
      token.set(res.token);
      onDone();
    } catch (err) { setError(err.message); }
  };
  return (
    <main className="narrow">
      <p><button onClick={onBack}>← Back to website</button></p>
      <div className="hero"><h1>Just say it. We deliver it.</h1>Twiggy Genie remembers your diet and allergies.</div>
      <form onSubmit={submit}>
        <label>Email<input type="email" required {...field("email")} /></label>
        <label>Password<input type="password" required minLength={8} {...field("password")} /></label>
        {signup && (<>
          <label>City<select {...field("city")}>{["Bengaluru","Mumbai","Delhi","Hyderabad","Chennai","Pune"].map((c) => <option key={c}>{c}</option>)}</select></label>
          <label>Diet<select {...field("diet")}>{["veg","jain","eggetarian","nonveg"].map((d) => <option key={d}>{d}</option>)}</select></label>
        </>)}
        <p className="error">{error}</p>
        <div className="row">
          <button>{signup ? "Create account" : "Log in"}</button>
          <button type="button" onClick={() => setSignup(!signup)}>{signup ? "I have an account" : "New here? Sign up"}</button>
        </div>
        {signup && <small>If you have allergies, add them in Profile after signing up.</small>}
      </form>
    </main>
  );
}
