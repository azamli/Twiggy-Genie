import DishImage from "./DishImage.jsx";

export default function RestaurantCard({ r, onOpen }) {
  return (
    <button className="card shop" onClick={onOpen}>
      <DishImage name={r.cuisine} />
      <h3>{r.name}</h3>
      <div>{r.cuisine}</div>
      <div><span className="badge">★ {r.rating || "New"}</span> {r.eta_minutes} min</div>
    </button>
  );
}
