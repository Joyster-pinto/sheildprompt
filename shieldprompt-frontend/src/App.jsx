import { useState } from "react";
import axios from "axios";

export default function App() {
  const [prompt, setPrompt] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const sendPrompt = async () => {
  setLoading(true);
  setResult(null);

  try {
    const res = await fetch("http://localhost:8000/analyze", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ prompt }),
    });

    if (!res.ok) {
      throw new Error("Backend error");
    }

    const data = await res.json();
    setResult(data);
  } catch (err) {
    console.error(err);
    alert("Error connecting to backend");
  } finally {
    // 🔑 THIS IS THE IMPORTANT FIX
    setLoading(false);
  }
};


  return (
  <div
    style={{
      width: "100vw",
      height: "100vh",
      display: "flex",
      justifyContent: "center",
      alignItems: "center",
      backgroundColor: "#121212",
    }}
  >
    <div
      style={{
        width: "100%",
        maxWidth: "600px", 
        padding: "32px",
        textAlign: "center",
      }}
    >
      <h1 style={{ color: "#ffffff", marginBottom: "8px" }}>
  🛡️ ShieldPrompt
</h1>

<p style={{ color: "#cccccc", marginBottom: "16px" }}>
  AI Prompt Injection Defense Framework
</p>
      <textarea
  rows={6}
  style={{
    width: "100%",
    marginTop: "12px",
    backgroundColor: "#1e1e1e",
    color: "#ffffff",
    border: "1px solid #444",
    padding: "10px",
    fontSize: "14px"
  }}
  placeholder="Enter your prompt here..."
  value={prompt}
  onChange={(e) => setPrompt(e.target.value)}
/>


      <br /><br />

      <button
  onClick={sendPrompt}
  disabled={loading}
  style={{
    marginTop: "16px",
    padding: "10px 18px",
    backgroundColor: "#2563eb",
    color: "#ffffff",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer"
  }}
>
  {loading ? "Analyzing..." : "Send Prompt"}
</button>


      {result && (
  <div style={{ marginTop: "24px", textAlign: "left" }}>
    <p style={{ color: "#f87171", fontWeight: "bold" }}>
      Threat Level: {result.threat_level}
    </p>

    <p style={{ color: "#facc15", fontWeight: "bold" }}>
      Action: {result.action}
    </p>

    <p style={{ color: "#e5e7eb" }}>
      Explanation: {result.explanation}
    </p>

    <p style={{ color: "#93c5fd" }}>
      AI Response: {result.ai_response}
    </p>
  </div>
)}

    </div>
  </div>
);


}
