import { useEffect, useState } from "react";
import { api } from "../api.js";

const CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune"];

export default function Navbar({ count, toggleCart, page, pages, go, logout }) {
  const [me, setMe] = useState(null);
  useEffect(() => { api.get("/profile").then(setMe).catch(() => {}); }, []);
  const save = (change) => api.put("/profile", { ...me, ...change }).then(() => location.reload()).catch((e) => alert(e.message));
  const locate = () => navigator.geolocation.getCurrentPosition(
    ({ coords }) => save({ lat: coords.latitude, lng: coords.longitude }),
    () => alert("Allow location access in your browser."));
  return (
    <nav>
      <strong>Twiggy Genie</strong>
      {me && (<>
        <select aria-label="City" value={me.city} onChange={(e) => save({ city: e.target.value, lat: null, lng: null })}>
          {[...new Set([me.city, ...CITIES])].map((c) => <option key={c}>{c}</option>)}
        </select>
        <button className={`pin ${me.lat != null ? "set" : ""}`} onClick={locate}
          aria-label="Use my location" title={me.lat != null ? "Location set" : "Use my location"}>
          <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z" />
            <circle cx="12" cy="10" r="2.5" />
          </svg>
        </button>
      </>)}
      {pages.map((p) => <button key={p} className={p === page ? "active" : ""} onClick={() => go(p)}>{p}</button>)}
      <button className={count ? "added" : ""} onClick={toggleCart}>🛒 Cart ({count})</button>
      <button onClick={logout}>Log out</button>
    </nav>
  );
}
