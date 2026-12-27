import { useEffect, useState } from "react";
import { api } from "../api.js";
import LocationPicker from "../components/LocationPicker.jsx";
import Orders from "./Orders.jsx";

export default function Profile() {
  const [p, setP] = useState(null);
  const [tab, setTab] = useState("Orders");
  const [note, setNote] = useState("");
  useEffect(() => {
    api.get("/profile").then((d) => setP({ ...d, allergens: d.allergens.join(", ") })).catch((e) => setNote(e.message));
  }, []);
  if (!p) return <p>{note || "Loading profile…"}</p>;
  const field = (k) => ({ value: p[k] ?? "", onChange: (e) => setP({ ...p, [k]: e.target.value }) });
  const save = (e) => {
    e.preventDefault();
    const allergens = p.allergens.split(",").map((a) => a.trim()).filter(Boolean);
    api.put("/profile", { ...p, allergens, budget: Number(p.budget) })
      .then(() => setNote("Profile saved")).catch((err) => setNote(err.message));
  };
  return (
    <>
      <header className="hero row">
        <span style={{ flex: 1 }}>
          <h1>{p.name || "Your account"}</h1>
          {[p.phone, p.email].filter(Boolean).join(" · ")}
        </span>
        <button onClick={() => setTab("Edit profile")}>Edit profile</button>
      </header>
      <div className="account">
        <div className="card side">
          {["Orders", "Edit profile"].map((t) => (
            <button key={t} className={t === tab ? "" : "plain"} onClick={() => setTab(t)}>{t}</button>
          ))}
        </div>
        {tab === "Orders" ? <div><Orders /></div> : (
          <form className="card" onSubmit={save}>
            <label>Name<input {...field("name")} /></label>
            <label>Phone<input type="tel" {...field("phone")} /></label>
            <label>Address<input {...field("address")} /></label>
            <label>City<input required {...field("city")} /></label>
            <LocationPicker lat={p.lat} lng={p.lng} onPick={(lat, lng) => setP((old) => ({ ...old, lat, lng }))} />
            <label>Diet<select {...field("diet")}>{["veg", "jain", "eggetarian", "nonveg"].map((d) => <option key={d}>{d}</option>)}</select></label>
            <label>Allergies (comma separated)<input {...field("allergens")} placeholder="peanut, dairy" /></label>
            <label>Default budget (₹)<input type="number" min="1" {...field("budget")} /></label>
            <button>Save profile</button> <span role="status">{note}</span>
          </form>
        )}
      </div>
    </>
  );
}
