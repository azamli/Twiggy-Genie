const STAGES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"];

export default function OrderStatus({ order, onCancel }) {
  const at = STAGES.indexOf(order.status);
  return (
    <div className="card">
      <h3>Order #{order.order_id}, ₹{order.total}</h3>
      <div>{order.items.map((i) => `${i.quantity} × ${i.name}`).join(", ")}</div>
      <div className="steps">{STAGES.map((s, i) => <i key={s} className={i <= at ? "on" : ""} />)}</div>
      <strong>{order.status.replaceAll("_", " ").toLowerCase()}</strong>{" "}
      {at === 0 || at === 1 ? <button onClick={onCancel}>Cancel order</button> : null}
    </div>
  );
}
