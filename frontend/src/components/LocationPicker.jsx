// import { useState } from "react";
//
// export default function LocationPicker({ lat, lng, onPick }) {
//   const [note, setNote] = useState("");
//   const locate = () => {
//     setNote("Location dhoondh rahe hain…");
//     navigator.geolocation.getCurrentPosition(
//       ({ coords }) => { onPick(coords.latitude, coords.longitude); setNote("Location mil gayi"); },
//       () => setNote("Location nahi mili. Browser mein permission do."),
//     );
//   };
//   return (
//     <p>
//       <button type="button" onClick={locate}>Use my location</button>{" "}
//       {lat != null && <span>{lat.toFixed(4)}, {lng.toFixed(4)} </span>}
//       <small>{note}</small>
//     </p>
//   );
// }
import { useState } from "react";

export default function LocationPicker({ lat, lng, onPick }) {
  const [note, setNote] = useState("");
  const locate = () => {
    setNote("Finding your location…");
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => { onPick(coords.latitude, coords.longitude); setNote("Location found"); },
      () => setNote("Could not get location. Allow it in your browser."),
    );
  };
  return (
    <p>
      <button type="button" onClick={locate}>Use my location</button>{" "}
      {lat != null && <span>{lat.toFixed(4)}, {lng.toFixed(4)} </span>}
      <small>{note}</small>
    </p>
  );
}
