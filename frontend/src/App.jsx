
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

const METHOD_NAMES = {
  basic: "Basic Prompt",
  engineered: "Engineered Prompt",
  multi_step: "LangChain Multi-Step",
  refinement: "Iterative Refinement"
};

function readStorage(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
}

function App() {
  // Travel Profile
  const [destination, setDestination] = useState("");
  const [duration, setDuration] = useState(3);
  const [budget, setBudget] = useState(500);
  const [travelStyle, setTravelStyle] = useState("Sightseeing");
  const [request, setRequest] = useState("");

  // Prompting Method
  const [method, setMethod] = useState("engineered");

  // Generated Result
  const [result, setResult] = useState("");
  const [resultMethod, setResultMethod] = useState("");
  const [responseTime, setResponseTime] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Iterative Refinement
  const [refinementRequest, setRefinementRequest] = useState("");
  const [refining, setRefining] = useState(false);
  const [activeProfile, setActiveProfile] = useState(null);
  const [refinementHistory, setRefinementHistory] = useState([]);

  // Profile Management
  const [profileMessage, setProfileMessage] = useState("");

  // History
  const [history, setHistory] = useState(
    () => readStorage("travelHistory", [])
  );

  // Get Current Travel Profile
  const getProfile = () => ({
    destination: destination.trim(),
    duration: Number(duration),
    budget: Number(budget),
    travelStyle,
    request,
    method
  });

  // Validate Travel Profile
  const validateProfile = () => {
    if (!destination.trim()) {
      return "Please enter a destination.";
    }

    if (!Number.isInteger(Number(duration)) || Number(duration) < 1) {
      return "Please enter a valid travel duration.";
    }

    if (budget === "" || !Number.isFinite(Number(budget)) || Number(budget) < 0) {
      return "Please enter a valid budget.";
    }

    return "";
  };

  // Save Travel Profile
  const saveProfile = () => {
    const validationError = validateProfile();

    if (validationError) {
      setProfileMessage(validationError);
      return;
    }

    localStorage.setItem(
      "travelProfile",
      JSON.stringify(getProfile())
    );

    setProfileMessage("Travel profile saved successfully.");
  };

  // Apply Travel Profile
  const applyProfile = (profile) => {
    setDestination(profile.destination);
    setDuration(profile.duration);
    setBudget(profile.budget);
    setTravelStyle(profile.travelStyle);
    setRequest(profile.request);
    setMethod(profile.method || "engineered");
  };

  // Load Travel Profile
  const loadProfile = () => {
    const profile = readStorage("travelProfile", null);

    if (!profile) {
      setProfileMessage("No saved travel profile found.");
      return;
    }

    applyProfile(profile);
    setProfileMessage("Travel profile loaded successfully.");
  };

  // Save Generated Plan to History
  const addHistory = (entry) => {
    const updatedHistory = [entry, ...history].slice(0, 20);

    setHistory(updatedHistory);

    localStorage.setItem(
      "travelHistory",
      JSON.stringify(updatedHistory)
    );
  };

  // Load Previous Travel Plan
  const loadHistory = (entry) => {
    applyProfile(entry.profile);
    setResult(entry.result);
    setResultMethod(entry.method);
    setResponseTime(entry.responseTime);

    setActiveProfile(entry.profile);
    setRefinementHistory(entry.refinementHistory || []);
    setRefinementRequest("");
    setError("");
  };

  // Clear History
  const clearHistory = () => {
    if (!window.confirm("Clear all travel history?")) {
      return;
    }

    setHistory([]);
    localStorage.removeItem("travelHistory");
  };

  // Generate Travel Plan
  const generatePlan = async () => {
    const validationError = validateProfile();

    if (validationError) {
      setError(validationError);
      return;
    }

    setLoading(true);
    setResult("");
    setError("");
    setResponseTime(null);
    setResultMethod("");

    const profile = getProfile();

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/generate",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify(profile)
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Failed to generate travel plan."
        );
      }

      setResult(data.result);
      setResultMethod(data.method);
      setResponseTime(data.response_time);
      setActiveProfile(profile);
      setRefinementRequest("");
      setRefinementHistory([]);

      // Save successful result
      addHistory({
        id: Date.now(),
        date: new Date().toLocaleString(),
        profile,
        result: data.result,
        method: data.method,
        responseTime: data.response_time
      });

    } catch (error) {
      setError(error.message);

    } finally {
      setLoading(false);
    }
  };

  // Refine Existing Travel Plan
  const refinePlan = async () => {

    if (!result || !activeProfile) {
      setError("Please generate a travel plan first.");
      return;
    }

    if (!refinementRequest.trim()) {
      setError("Please enter a refinement request.");
      return;
    }

    setRefining(true);
    setError("");

    const currentRequest = refinementRequest.trim();

    const updatedRefinementHistory = [
      ...refinementHistory,
      currentRequest
    ];

    try {

      const response = await fetch(
        "http://127.0.0.1:8000/refine",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            destination: activeProfile.destination,
            duration: Number(activeProfile.duration),
            budget: Number(activeProfile.budget),
            travelStyle: activeProfile.travelStyle,
            request: activeProfile.request,
            previous_plan: result,
            refinement_request: updatedRefinementHistory.join("\n")
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Failed to refine travel plan."
        );
      }

      setResult(data.result);
      setResultMethod(data.method);
      setResponseTime(data.response_time);
      setRefinementHistory(updatedRefinementHistory);
      setRefinementRequest("");

      // Save refined result to history
      addHistory({
        id: Date.now(),
        date: new Date().toLocaleString(),
        profile: activeProfile,
        result: data.result,
        method: data.method,
        responseTime: data.response_time,
        refinementHistory: updatedRefinementHistory
      });

    } catch (error) {

      setError(error.message);

    } finally {

      setRefining(false);
    }
  };

  return (
    <div className="container">
      <h1>Personalized AI Travel Planner</h1>
      <p>Plan your trip based on your preferences.</p>

      <div className="layout">

        {/* Travel Profile */}
        <section className="profile">
          <h2>Travel Profile</h2>

          <label>Destination</label>
          <input
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
            placeholder="e.g. New York"
            disabled={loading || refining}
          />

          <label>Travel Duration (Days)</label>
          <input
            type="number"
            min="1"
            value={duration}
            onChange={(e) => setDuration(e.target.value)}
            disabled={loading || refining}
          />

          <label>Total Budget (USD)</label>
          <input
            type="number"
            min="0"
            value={budget}
            onChange={(e) => setBudget(e.target.value)}
            disabled={loading || refining}
          />

          <label>Travel Style</label>
          <select
            value={travelStyle}
            onChange={(e) => setTravelStyle(e.target.value)}
            disabled={loading || refining}
          >
            <option>Sightseeing</option>
            <option>Food and Dining</option>
            <option>Shopping</option>
            <option>Adventure</option>
            <option>Relaxation</option>
          </select>

          {/* Profile Management */}
          <div className="profile-actions">
            <button
              className="secondary-button"
              onClick={saveProfile}
              disabled={loading || refining}
            >
              Save Profile
            </button>

            <button
              className="secondary-button"
              onClick={loadProfile}
              disabled={loading || refining}
            >
              Load Profile
            </button>
          </div>

          {profileMessage && (
            <p className="profile-message">
              {profileMessage}
            </p>
          )}
        </section>

        {/* Main Content */}
        <section className="main-content">
          <h2>Travel Request</h2>

          <textarea
            value={request}
            onChange={(e) => setRequest(e.target.value)}
            placeholder="What would you like to do during your trip?"
            rows={5}
            disabled={loading || refining}
          />

          <p className="character-count">
            {request.length} characters
          </p>

          {/* Prompting Method */}
          <div className="method-section">
            <label>Prompting Method</label>

            <select
              value={method}
              onChange={(e) => setMethod(e.target.value)}
              disabled={loading || refining}
            >
              <option value="basic">
                Basic Prompt
              </option>

              <option value="engineered">
                Engineered Prompt
              </option>

              <option value="multi_step">
                LangChain Multi-Step
              </option>
            </select>

            <p className="method-description">
              {method === "basic" &&
                "Generate a travel plan using a simple prompt."}

              {method === "engineered" &&
                "Use role, context, constraints, and output formatting."}

              {method === "multi_step" &&
                "Analyze requirements, recommend activities, and generate an itinerary."}
            </p>
          </div>

          <button
            onClick={generatePlan}
            disabled={loading || refining}
          >
            {loading
              ? "Generating..."
              : "Generate Travel Plan"}
          </button>

          {error && (
            <p className="error-message">{error}</p>
          )}

          {/* Generated Travel Plan */}
          <h2>Your Travel Plan</h2>

          {result && (
            <div className="result-info">
              <span>
                Method: {METHOD_NAMES[resultMethod]}
              </span>

              <span>
                Response Time: {responseTime} seconds
              </span>
            </div>
          )}

          <div className="result">
            <ReactMarkdown>
              {loading
                ? "Generating your personalized travel plan..."
                : result ||
                  "Your personalized itinerary will appear here."}
            </ReactMarkdown>
          </div>

          {/* Iterative Refinement */}
          {result && !loading && (
            <div className="refinement-section">

              <h2>Refine Your Travel Plan</h2>

              <p className="refinement-description">
                Not satisfied with your itinerary?
                Tell us what you would like to change.
              </p>

              <textarea
                value={refinementRequest}
                onChange={(e) => setRefinementRequest(e.target.value)}
                placeholder="e.g. Recommend more indoor activities or reduce the budget."
                rows={3}
                disabled={refining}
              />

              <button
                className="refinement-button"
                onClick={refinePlan}
                disabled={refining || !refinementRequest.trim()}
              >
                {refining
                  ? "Refining Travel Plan..."
                  : "Refine Travel Plan"}
              </button>

              {refinementHistory.length > 0 && (
                <div className="refinement-history">

                  <h3>Refinement Requests</h3>

                  {refinementHistory.map((item, index) => (
                    <div
                      className="refinement-history-item"
                      key={index}
                    >
                      <strong>Request {index + 1}:</strong> {item}
                    </div>
                  ))}

                </div>
              )}

            </div>
          )}
        </section>
      </div>

      {/* Travel History */}
      <section className="history-section">
        <div className="history-header">
          <h2>Conversation History</h2>

          <button
            className="clear-button"
            onClick={clearHistory}
            disabled={loading || refining || history.length === 0}
          >
            Clear History
          </button>
        </div>

        {history.length === 0 ? (
          <p className="empty-history">
            No previous travel plans.
          </p>
        ) : (
          history.map((entry) => (
            <div className="history-item" key={entry.id}>
              <div>
                <strong>{entry.profile.destination}</strong>

                <p>
                  {entry.profile.duration} Days ·
                  ${entry.profile.budget} ·
                  {entry.profile.travelStyle}
                </p>

                <p>
                  {METHOD_NAMES[entry.method]} ·
                  {entry.responseTime}s
                </p>

                <small>{entry.date}</small>
              </div>

              <button
                className="secondary-button"
                onClick={() => loadHistory(entry)}
                disabled={loading || refining}
              >
                View Plan
              </button>
            </div>
          ))
        )}
      </section>
    </div>
  );
}

export default App;
