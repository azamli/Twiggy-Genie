import { useEffect, useState } from "react";
import { api } from "../api.js";
import DishImage from "./DishImage.jsx";

export default function CartPanel({ cart, refresh, onError, onPlaced }) {
  const [c, setChecks] = useState(null);
  useEffect(() => { api.get("/cart/checks").then(setChecks).catch(() => {}); }, [cart]);
  const [preview, setPreview] = useState(null);
  const [sureLarge, setSureLarge] = useState(false);
  const [busy, setBusy] = useState(false);
  useEffect(() => { setPreview(null); setSureLarge(false); }, [cart]);
  const review = () => api.post("/orders/preview").then(setPreview).catch((e) => onError(e.message));
  const place = async () => {
    if (preview.needs_extra_confirmation && !sureLarge) return setSureLarge(true);
    setBusy(true);
    try {
      await api.post("/orders", { confirmation_id: preview.confirmation_id, confirm_large: sureLarge });
      refresh();
      onPlaced();
    } catch (e) { onError(e.message); setPreview(null); }
    setBusy(false);
  };
  const set = (dish_id, quantity) =>
    api.put("/cart", { dish_id, quantity }).then(refresh).catch((e) => onError(e.message));
  return (
    <aside>
      <div className="card">
        <h3>Your cart</h3>
        {!cart.items.length && <p>Your cart is empty. Add a dish or ask Genie.</p>}
        {cart.items.map((i) => (
          <div key={i.dish_id} className="row line">
            <DishImage name={i.name} />
            <span style={{ flex: 1 }}>{i.name}<br />₹{i.price}</span>
            <button aria-label={`Remove one ${i.name}`} onClick={() => set(i.dish_id, i.quantity - 1)}>−</button>
            {i.quantity}
            <button aria-label={`Add one ${i.name}`} onClick={() => set(i.dish_id, i.quantity + 1)}>+</button>
          </div>
        ))}
        <h3>Item total ₹{cart.total}</h3>
        {cart.items.length > 0 && !preview && <button onClick={review}>Review order</button>}
        {preview && (
          <div role="status">
            <p>Order {preview.items.length} dish(es) for ₹{preview.total}?{preview.over_budget && " This is above your budget."}</p>
            {sureLarge && <p className="error">This is above ₹2,000. Confirm once more.</p>}
            <button disabled={busy} onClick={place}>{sureLarge ? "Yes, place large order" : "Confirm order"}</button>{" "}
            <button onClick={() => setPreview(null)}>Not now</button>
          </div>
        )}
      </div>
      {c && cart.items.length > 0 && (
        <div className="card">
          <h3>Order safety checks</h3>
          <div>Diet: {c.diet}</div>
          <div>Allergies blocked: {c.allergens.join(", ") || "none saved in profile"}</div>
          <div>City: {c.city}</div>
          <div>Budget ₹{c.budget}: {cart.total <= c.budget ? "✓ within limit" : "✗ over limit"}</div>
          {c.problems.length ? c.problems.map((p) => <div key={p} className="error">✗ {p}</div>) : <div>✓ No diet or allergy conflict</div>}
        </div>
      )}
    </aside>
  );
}
