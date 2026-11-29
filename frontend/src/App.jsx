
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

function App() {
  const [destination, setDestination] = useState("");
  const [duration, setDuration] = useState(3);
  const [budget, setBudget] = useState(500);
  const [travelStyle, setTravelStyle] = useState("Sightseeing");
  const [request, setRequest] = useState("");
  const [result, setResult] = useState("");
  const [loading, setLoading] = useState(false);


  const generatePlan = async () => {
    setLoading(true);
    setResult("");

    try {
      const response = await fetch("http://127.0.0.1:8000/generate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
        destination: destination,
        duration: Number(duration),
        budget: Number(budget),
        travelStyle: travelStyle,
        request: request,
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to generate travel plan.");
      }

      const data = await response.json();
      setResult(data.result);

    } catch (error) {
      setResult("Error: " + error.message);
    } finally {
      setLoading(false);
    }
  };


  return (
    <div className="container">
      <h1>Personalized AI Travel Planner</h1>
      <p>Plan your trip based on your preferences.</p>

      <div className="layout">
        <section className="profile">
          <h2>Travel Profile</h2>

          <label>Destination</label>
          <input
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
            placeholder="e.g. New York"
          />

          <label>Travel Duration (Days)</label>
          <input
            type="number"
            min="1"
            value={duration}
            onChange={(e) => setDuration(e.target.value)}
          />

          <label>Total Budget (USD)</label>
          <input
            type="number"
            min="0"
            value={budget}
            onChange={(e) => setBudget(e.target.value)}
          />

          <label>Travel Style</label>
          <select
            value={travelStyle}
            onChange={(e) => setTravelStyle(e.target.value)}
          >
            <option>Sightseeing</option>
            <option>Food and Dining</option>
            <option>Shopping</option>
            <option>Adventure</option>
            <option>Relaxation</option>
          </select>
        </section>

        <section className="main-content">
          <h2>Travel Request</h2>

          <textarea
            value={request}
            onChange={(e) => setRequest(e.target.value)}
            placeholder="What would you like to do during your trip?"
            rows={5}
          />

          <p className="character-count">
            {request.length} characters
          </p>

          <button onClick={generatePlan} disabled={loading}>
            {loading ? "Generating..." : "Generate Travel Plan"}
          </button>

          <h2>Your Travel Plan</h2>
          <div className="result">
            <ReactMarkdown>
              {result || "Your personalized itinerary will appear here."}
            </ReactMarkdown>
          </div>
        </section>
      </div>
    </div>
  );
}

export default App;
