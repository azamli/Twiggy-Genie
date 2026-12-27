import DishImage from "../components/DishImage.jsx";
import Footer from "../components/Footer.jsx";

const FOODS = ["Biryani", "Dosa", "Paneer", "Noodles", "Chicken", "Jamun"];

export default function Landing({ open }) {
  return (
    <>
      <nav>
        <strong>Twiggy Genie</strong>
        <button onClick={() => open("login")}>Log in</button>
        <button className="active" onClick={() => open("signup")}>Sign up</button>
      </nav>
      <main>
        <section className="hero">
          <h1>Tell Genie what you are craving.</h1>
          <p>Order food by typing or speaking, with your diet, allergies and budget kept in mind.</p>
          <button onClick={() => open("signup")}>Order now</button>
        </section>
        <h2>Popular food</h2>
        <div className="chips">
          {FOODS.map((f) => (
            <button className="chip" key={f} onClick={() => open("signup")}>
              <DishImage name={f} />{f === "Jamun" ? "Sweets" : f}
            </button>
          ))}
        </div>
        <h2>How it works</h2>
        <div className="grid">
          <div className="card"><h3>1. Ask</h3>“Veg dinner under ₹300, no peanuts.”</div>
          <div className="card"><h3>2. Review</h3>Check your cart and the safety checks.</div>
          <div className="card"><h3>3. Confirm</h3>Nothing is ordered until you say yes.</div>
        </div>
      </main>
      <Footer />
    </>
  );
}
