import { useState } from "react";

// [photo file name, words that match]; the first match wins
const KINDS = [
  ["north-indian", ["north indian"]],
  ["dosa", ["south indian"]],
  ["noodles", ["chinese"]],
  ["chaat", ["street"]],
  ["pizza", ["italian"]],
  ["biryani", ["biryani"]],
  ["dosa", ["dosa", "upma", "uttapam"]],
  ["idli", ["idli", "vada sambar", "medu"]],
  ["noodles", ["noodle", "manchurian", "ramen"]],
  ["pizza", ["pizza"]],
  ["burger", ["burger"]],
  ["roll", ["roll", "wrap"]],
  ["chaat", ["chaat", "puri", "pav", "dabeli"]],
  ["dessert", ["dessert", "jamun", "cake", "kulfi", "halwa", "ice cream", "brownie", "rasmalai"]],
  ["paneer", ["paneer"]],
  ["chicken", ["chicken", "mutton", "fish"]],
  ["rice", ["rice"]],
];

export default function DishImage({ name }) {
  const [missing, setMissing] = useState(null);
  const text = name.toLowerCase();
  const [file] = KINDS.find(([, words]) => words.some((w) => text.includes(w))) || ["default"];
  if (missing === file) return <div className="food" aria-hidden="true" />;
  return <img className="food" src={`/food/${file}.jpg`} alt="" onError={() => setMissing(file)} />;
}
