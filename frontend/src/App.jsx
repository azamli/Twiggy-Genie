import { useCallback, useEffect, useState } from "react";
import { api, token } from "./api.js";
import CartPanel from "./components/CartPanel.jsx";
import Footer from "./components/Footer.jsx";
import Navbar from "./components/Navbar.jsx";
import AddRestaurant from "./pages/AddRestaurant.jsx";
import Home from "./pages/Home.jsx";
import Login from "./pages/Login.jsx";
import Orders from "./pages/Orders.jsx";
import Profile from "./pages/Profile.jsx";

export default function App() {
  const [logged, setLogged] = useState(!!token.get());
  const [page, setPage] = useState("Home");

  const [auth, setAuth] = useState(null); // "login" or "signup" when the form is open
  const [city, setCity] = useState("Bengaluru"); // used before login
  useEffect(() => {
    const ask = () => setAuth("login");
    window.addEventListener("need-login", ask);
    return () => window.removeEventListener("need-login", ask);
  }, []);
  const [cart, setCart] = useState({ items: [], total: 0 });
  const [open, setOpen] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");
  const refresh = useCallback(() => api.get("/cart").then(setCart).catch((e) => setError(e.message)), []);
  const count = cart.items.reduce((n, i) => n + i.quantity, 0);
  useEffect(() => { if (logged) refresh(); }, [logged, page, refresh]);
  useEffect(() => { setOpen(count > 0); }, [count > 0]); // opens with the first item

  if (!logged && auth) {
    return <Login start={auth} onBack={() => setAuth(null)}
      onDone={() => { setAuth(null); setPage("Home"); setLogged(true); }} />;
  }
  if (!logged) {
    return (
      <>
        <nav>
          <strong>Twiggy Genie</strong>
          <select aria-label="City" value={city} onChange={(e) => setCity(e.target.value)}>
            {["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune"].map((c) => <option key={c}>{c}</option>)}
          </select>
          <button onClick={() => setAuth("login")}>Log in</button>
          <button className="active" onClick={() => setAuth("signup")}>Sign up</button>
        </nav>
        <main>
          <Home city={city} cart={cart} refresh={refresh} results={results} setResults={setResults} />
        </main>
        <Footer />
      </>
    );
  }

  const pages = {
    Home: <Home cart={cart} refresh={refresh} results={results} setResults={setResults} />,
    Orders: <Orders />,
    Profile: <Profile />,
    "Add restaurant": <AddRestaurant />,
  };
  return (
    <>
      <Navbar count={count} toggleCart={() => setOpen(!open)} page={page} pages={Object.keys(pages)} go={(p) => { setPage(p); }}
        logout={() => { token.clear(); setResults(null); setCart({ items: [], total: 0 }); setLogged(false); }} />
      {open && (
        <div className="drawer">
          <button onClick={() => setOpen(false)}>✕ Close cart</button>
          <p className="error" role="alert">{error}</p>
          <CartPanel cart={cart} refresh={() => { setError(""); refresh(); }} onError={setError}
            onPlaced={() => { setOpen(false); setPage("Orders"); }} />
        </div>
      )}
      <main>{pages[page]}</main>
      <Footer />
    </>
  );
}
