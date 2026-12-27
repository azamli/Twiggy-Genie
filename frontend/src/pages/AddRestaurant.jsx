// import { useState } from "react";
// import { api } from "../api.js";
// import LocationPicker from "../components/LocationPicker.jsx";
//
// const EMPTY = { name: "", price: "", veg_type: "veg", spice_level: 2, prep_minutes: 15, allergens: "" };
//
// export default function AddRestaurant() {
//   const [shop, setShop] = useState({ name: "", city: "", cuisine: "", lat: null, lng: null });
//   const [dishes, setDishes] = useState([EMPTY]);
//   const [note, setNote] = useState("");
//   const s = (k) => ({ required: true, value: shop[k], onChange: (e) => setShop({ ...shop, [k]: e.target.value }) });
//   const d = (i, k) => ({ value: dishes[i][k], onChange: (e) => setDishes(dishes.map((x, n) => (n === i ? { ...x, [k]: e.target.value } : x))) });
//
//   const save = async (e) => {
//     e.preventDefault();
//     if (shop.lat == null) return setNote("Pehle restaurant ki location add karo.");
//     const list = dishes.map((x) => ({
//       ...x, price: Number(x.price), spice_level: Number(x.spice_level), prep_minutes: Number(x.prep_minutes),
//       allergens: x.allergens.split(",").map((a) => a.trim().toLowerCase()).filter(Boolean),
//     }));
//     try {
//       const res = await api.post("/owner/restaurants", { ...shop, dishes: list });
//       setNote(`${res.restaurant_id} submit ho gaya. Approval ke baad dikhega.`);
//     } catch (err) { setNote(err.message); }
//   };
//
//   return (
//     <form className="narrow" onSubmit={save}>
//       <h2>Add your restaurant</h2>
//       <label>Restaurant name<input {...s("name")} /></label>
//       <label>City<input {...s("city")} /></label>
//       <label>Cuisine<input {...s("cuisine")} /></label>
//       <LocationPicker lat={shop.lat} lng={shop.lng} onPick={(lat, lng) => setShop((o) => ({ ...o, lat, lng }))} />
//       {dishes.map((_, i) => (
//         <fieldset className="card" key={i}>
//           <label>Dish name<input required {...d(i, "name")} /></label>
//           <label>Price (₹)<input required type="number" min="1" {...d(i, "price")} /></label>
//           <label>Type<select {...d(i, "veg_type")}><option>veg</option><option>egg</option><option>nonveg</option></select></label>
//           <label>Spice (1 to 5)<input type="number" min="1" max="5" {...d(i, "spice_level")} /></label>
//           <label>Prep time (min)<input type="number" min="1" {...d(i, "prep_minutes")} /></label>
//           <label>Allergens (khali matlab koi nahi)<input {...d(i, "allergens")} placeholder="dairy, gluten" /></label>
//         </fieldset>
//       ))}
//       <p className="row">
//         <button type="button" onClick={() => setDishes([...dishes, EMPTY])}>Add another dish</button>
//         <button>Submit restaurant</button>
//       </p>
//       <p role="status">{note}</p>
//     </form>
//   );
// }
import { useState } from "react";
import { api } from "../api.js";
import LocationPicker from "../components/LocationPicker.jsx";

const EMPTY = { name: "", price: "", veg_type: "veg", spice_level: 2, prep_minutes: 15, allergens: "" };

export default function AddRestaurant() {
  const [shop, setShop] = useState({ name: "", city: "", cuisine: "", lat: null, lng: null });
  const [dishes, setDishes] = useState([EMPTY]);
  const [note, setNote] = useState("");
  const s = (k) => ({ required: true, value: shop[k], onChange: (e) => setShop({ ...shop, [k]: e.target.value }) });
  const d = (i, k) => ({ value: dishes[i][k], onChange: (e) => setDishes(dishes.map((x, n) => (n === i ? { ...x, [k]: e.target.value } : x))) });

  const save = async (e) => {
    e.preventDefault();
    if (shop.lat == null) return setNote("Add the restaurant location first.");
    const list = dishes.map((x) => ({
      ...x, price: Number(x.price), spice_level: Number(x.spice_level), prep_minutes: Number(x.prep_minutes),
      allergens: x.allergens.split(",").map((a) => a.trim().toLowerCase()).filter(Boolean),
    }));
    try {
      const res = await api.post("/owner/restaurants", { ...shop, dishes: list });
      setNote(`${res.restaurant_id} submitted. It will appear after approval.`);
    } catch (err) { setNote(err.message); }
  };

  return (
    <form className="narrow" onSubmit={save}>
      <h2>Add your restaurant</h2>
      <label>Restaurant name<input {...s("name")} /></label>
      <label>City<input {...s("city")} /></label>
      <label>Cuisine<input {...s("cuisine")} /></label>
      <LocationPicker lat={shop.lat} lng={shop.lng} onPick={(lat, lng) => setShop((o) => ({ ...o, lat, lng }))} />
      {dishes.map((_, i) => (
        <fieldset className="card" key={i}>
          <label>Dish name<input required {...d(i, "name")} /></label>
          <label>Price (₹)<input required type="number" min="1" {...d(i, "price")} /></label>
          <label>Type<select {...d(i, "veg_type")}><option>veg</option><option>egg</option><option>nonveg</option></select></label>
          <label>Spice (1 to 5)<input type="number" min="1" max="5" {...d(i, "spice_level")} /></label>
          <label>Prep time (min)<input type="number" min="1" {...d(i, "prep_minutes")} /></label>
          <label>Allergens (leave empty if none)<input {...d(i, "allergens")} placeholder="dairy, gluten" /></label>
        </fieldset>
      ))}
      <p className="row">
        <button type="button" onClick={() => setDishes([...dishes, EMPTY])}>Add another dish</button>
        <button>Submit restaurant</button>
      </p>
      <p role="status">{note}</p>
    </form>
  );
}
