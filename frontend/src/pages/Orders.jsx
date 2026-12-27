// import { useCallback, useEffect, useState } from "react";
// import { api } from "../api.js";
// import OrderStatus from "../components/OrderStatus.jsx";
//
// export default function Orders() {
//   const [orders, setOrders] = useState(null);
//   const [error, setError] = useState("");
//   const load = useCallback(() => api.get("/orders").then(setOrders).catch((e) => setError(e.message)), []);
//   useEffect(() => {
//     load();
//     const timer = setInterval(load, 5000);
//     return () => clearInterval(timer);
//   }, [load]);
//   return (
//     <>
//       <h2>Your orders</h2>
//       <p className="error">{error}</p>
//       {orders?.length === 0 && <p>Abhi koi order nahi. Home se pehla order karo.</p>}
//       <div className="grid">
//         {orders?.map((o) => (
//           <OrderStatus key={o.order_id} order={o}
//             onCancel={() => api.post(`/orders/${o.order_id}/cancel`).then(load).catch((e) => setError(e.message))} />
//         ))}
//       </div>
//     </>
//   );
// }
import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import OrderStatus from "../components/OrderStatus.jsx";

export default function Orders() {
  const [orders, setOrders] = useState(null);
  const [error, setError] = useState("");
  const load = useCallback(() => api.get("/orders").then(setOrders).catch((e) => setError(e.message)), []);
  useEffect(() => {
    load();
    const timer = setInterval(load, 5000);
    return () => clearInterval(timer);
  }, [load]);
  return (
    <>
      <h2>Your orders</h2>
      <p className="error">{error}</p>
      {orders?.length === 0 && <p>No orders yet. Place your first order from Home.</p>}
      <div className="grid">
        {orders?.map((o) => (
          <OrderStatus key={o.order_id} order={o}
            onCancel={() => api.post(`/orders/${o.order_id}/cancel`).then(load).catch((e) => setError(e.message))} />
        ))}
      </div>
    </>
  );
}
