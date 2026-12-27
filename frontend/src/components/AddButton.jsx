import { api } from "../api.js";

export default function AddButton({ id, cart, onChange, onError, disabled }) {
  const added = cart.items.some((i) => i.dish_id === id);
  const put = (dish_id, quantity) => api.put("/cart", { dish_id, quantity });
  const toggle = async () => {
    onError("");
    try {
      await put(id, added ? 0 : 1);
    } catch (e) {
      if (!e.message.includes("another restaurant") ||
          !confirm("Your cart has food from another restaurant. Replace it with this dish?")) {
        return onError(e.message);
      }
      try {
        for (const item of cart.items) await put(item.dish_id, 0);
        await put(id, 1);
      } catch (err) { onError(err.message); }
    }
    onChange();
  };
  return (
    <button type="button" className={added ? "added" : ""} disabled={disabled && !added} onClick={toggle}
      title={added ? "Tap to remove" : "Add to cart"}>
      {added ? "✓ Added" : "Add to cart"}
    </button>
  );
}
