import { useEffect, useState } from "react";
import { api } from "../api.js";
import Chat from "./Chat.jsx";
import AddButton from "../components/AddButton.jsx";
import DishImage from "../components/DishImage.jsx";
import RestaurantCard from "../components/RestaurantCard.jsx";

const CATEGORIES = ["Biryani", "Dosa", "Paneer", "Noodles", "Chicken", "Rice", "Roll", "Jamun"];

export default function Home({ city, cart, refresh, results, setResults }) {
  const where = city ? `&city=${city}` : ""; // only visitors send a city
  const [query, setQuery] = useState("");
  const [dishes, setDishes] = useState([]);
  const [veg, setVeg] = useState(false);
  const [list, setList] = useState(null);
  const [menu, setMenu] = useState(null);
  const [error, setError] = useState("");
  const fail = (e) => setError(e.message);

  useEffect(() => { api.get(`/restaurants?veg=${veg}${where}`).then(setList).catch(fail); }, [veg, where]);
  useEffect(() => {
    setDishes([]);
    if (query.trim().length < 2) return;
    let current = true;
    const timer = setTimeout(() => {
      api.get(`/restaurants/dishes?q=${encodeURIComponent(query)}&veg=${veg}${where}`)
        .then((r) => current && setDishes(r)).catch(fail);
    }, 300);
    return () => { current = false; clearTimeout(timer); };
  }, [query, veg, where]);

  const open = (id) => api.get(`/restaurants/${id}/menu?${where}`).then(setMenu).catch(fail);
  const [width, setWidth] = useState(340);
  const resize = (w) => setWidth(w < 140 ? 0 : Math.min(Math.max(w, 260), 640)); // drag far left to collapse
  const drag = (e) => {
    const left = e.currentTarget.parentElement.getBoundingClientRect().left;
    const move = (ev) => resize(ev.clientX - left);
    const stop = () => { window.removeEventListener("pointermove", move); window.removeEventListener("pointerup", stop); };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", stop);
  };
  const [ask, setAsk] = useState(null);
  const sentence = query.trim().split(/\s+/).length > 3;
  const askGenie = (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    setAsk({ text: query, id: Date.now() });
    setQuery("");
  };
  const dishRow = (d, detail, disabled) => (
    <div className="card row" key={d.id}>
      <span style={{ flex: 1 }}>
        <span className={`dot ${d.veg_type === "veg" ? "veg" : ""}`} title={d.veg_type} />
        <strong>{d.name}</strong>
        <div>₹{d.price} · ★ {d.rating || "New"}</div>
        <small>{detail}</small>
      </span>
      <DishImage name={d.name} />
      <AddButton id={d.id} cart={cart} disabled={disabled} onChange={refresh} onError={setError} />
    </div>
  );

  const searching = !sentence && query.trim().length >= 2;
  return (
    <>
      <div className={`cols ${width ? "" : "closed"}`} style={{ "--side": `${width}px` }}>
      <Chat onChange={refresh} onDishes={(r) => { setResults({ ...r, title: "your request" }); setMenu(null); setQuery(""); }} ask={ask} />
      <div className="divider" role="separator" aria-label="Resize Genie sidebar" aria-orientation="vertical" tabIndex={0}
        onPointerDown={drag} onDoubleClick={() => setWidth(width ? 0 : 340)}
        onKeyDown={(e) => {
          if (e.key === "ArrowLeft") resize(width - 40);
          if (e.key === "ArrowRight") resize(width ? width + 40 : 340);
        }} />
      <section>
      <form onSubmit={askGenie}>
        <input type="search" aria-label="Search dishes or cuisines" placeholder="Search dishes, or type a request and press Enter"
          value={query} onChange={(e) => { setQuery(e.target.value); setMenu(null); }} />
        {sentence && <p><button>Ask Genie</button> Press Enter to ask Genie.</p>}
      </form>
      <div className="chips">
        {CATEGORIES.map((c) => (
          <button className="chip" key={c} onClick={() => { setQuery(c); setMenu(null); }}>
            <DishImage name={c} />{c === "Jamun" ? "Sweets" : c}
          </button>
        ))}
      </div>
      <label><input type="checkbox" style={{ width: "auto" }} checked={veg} onChange={(e) => setVeg(e.target.checked)} /> Veg only</label>
      <p className="error" role="alert">{error}</p>

          {results && !searching && !menu ? (<>
            <div className="row">
              <h2 style={{ flex: 1 }}>Results for “{results.title}”</h2>
              <button onClick={() => setResults(null)}>Show restaurants</button>
            </div>
            <div className="dishes">
              {results.items.map((d) => (
                <div className="card dish" key={d.id}>
                  <AddButton id={d.id} cart={cart} onChange={refresh} onError={setError} />
                  <DishImage name={d.name} />
                  <strong>{d.name}</strong>
                  <span><span className={`dot ${d.veg_type === "veg" ? "veg" : ""}`} />₹{d.price}</span>
                  <small>{d.restaurant}</small>
                </div>
              ))}
            </div>
          </>) : searching ? (<>
            <h2>Dishes for “{query}”</h2>
            {!dishes.length && <p>No matching dishes found.</p>}
            {dishes.map((d) => dishRow(d, `${d.restaurant} · ${d.eta_minutes} min`, false))}
          </>) : menu ? (<>
            <button onClick={() => setMenu(null)}>Back to restaurants</button>
            <h2>{menu.name}</h2>
            {menu.dishes.filter((d) => !veg || d.veg_type === "veg").map((d) =>
              dishRow(d, d.blocked_reason || `${d.eta_minutes} min · spice ${d.spice_level}/5`,
                !!d.blocked_reason || !menu.is_open))}
          </>) : (<>
            <h2>Top restaurants</h2>
            {!list && <p>Loading restaurants…</p>}
            {list?.length === 0 && <p>No open restaurants match your city and diet.</p>}
            <div className="grid">{list?.map((r) => <RestaurantCard key={r.id} r={r} onOpen={() => open(r.id)} />)}</div>
          </>)}
      </section>
      </div>
    </>
  );
}
