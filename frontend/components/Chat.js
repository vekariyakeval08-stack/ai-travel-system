"use client";

import { useState, useEffect } from "react";
import { useSession, signOut } from "next-auth/react";

export default function Chat() {
  const { data: session } = useSession();

  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sessionId, setSessionId] = useState("");
  const [userName, setUserName] = useState("");

  // ✅ Check login + user setup
  useEffect(() => {
    if (!session) {
      window.location.href = "/";
      return;
    }

    const email = session.user.email;
    const name = localStorage.getItem(email);

    // ✅ If first time → go setup page
    if (!name) {
      window.location.href = "/setup";
      return;
    }

    setUserName(name);
    setSessionId(email);
  }, [session]);

  // ✅ Send message to backend
  const sendMessage = async () => {
    if (!input.trim()) return;

    const userText = input;

    // Add user message
    setMessages((prev) => [
      ...prev,
      { sender: "user", text: userText },
    ]);

    setInput("");

    try {
      const res = await fetch("http://127.0.0.1:8000/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: userText,
          session_id: sessionId,
        }),
      });

      const data = await res.json();

      // Add bot message
      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text: data?.answer || "⚠️ No response",
        },
      ]);
    } catch (err) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: "❌ Error connecting to AI" },
      ]);
    }
  };

  // ✅ Logout (Google + app)
  const handleLogout = () => {
    localStorage.removeItem("session_id");
    signOut(); // 🔥 Google logout
  };

  return (
    <div style={{ padding: "20px" }}>
      
      {/* 🔝 HEADER */}
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        <h2>✈️ AI Travel Assistant</h2>

        <button
          onClick={handleLogout}
          style={{
            background: "red",
            color: "white",
            padding: "6px 12px",
            border: "none",
            borderRadius: "6px",
          }}
        >
          Logout
        </button>
      </div>

      {/* 👤 USER INFO */}
      <p>👤 {userName}</p>

      {/* 💬 CHAT BOX */}
      <div
        style={{
          height: "300px",
          overflowY: "auto",
          border: "1px solid gray",
          padding: "10px",
          marginBottom: "10px",
          borderRadius: "8px",
        }}
      >
        {messages.map((msg, i) => (
          <div
            key={i}
            style={{
              textAlign: msg.sender === "user" ? "right" : "left",
              margin: "5px 0",
            }}
          >
            <span
              style={{
                background: msg.sender === "user" ? "#007bff" : "#eee",
                color: msg.sender === "user" ? "#fff" : "#000",
                padding: "8px 12px",
                borderRadius: "10px",
                display: "inline-block",
              }}
            >
              {msg.text}
            </span>
          </div>
        ))}
      </div>

      {/* ⌨️ INPUT */}
      <input
        style={{
          padding: "8px",
          width: "70%",
          borderRadius: "6px",
          border: "1px solid gray",
        }}
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder="Ask about travel..."
        onKeyDown={(e) => e.key === "Enter" && sendMessage()}
      />

      {/* 📤 SEND BUTTON */}
      <button
        style={{
          padding: "8px 12px",
          marginLeft: "10px",
          borderRadius: "6px",
        }}
        onClick={sendMessage}
      >
        Send
      </button>
    </div>
  );
}