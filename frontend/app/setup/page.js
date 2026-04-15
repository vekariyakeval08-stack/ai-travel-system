"use client";

import { useState } from "react";
import { useSession } from "next-auth/react";
import { useRouter } from "next/navigation";

export default function Setup() {
  const { data: session } = useSession();
  const [name, setName] = useState("");
  const router = useRouter();

  const handleSave = () => {
    if (!name.trim()) return;

    const email = session.user.email;

    // ✅ Save ONLY once
    localStorage.setItem(email, name);
    localStorage.setItem("session_id", email);

    router.push("/chat");
  };

  return (
    <div style={{ textAlign: "center", marginTop: "100px" }}>
      <h2>Enter Your Name (First Time Only)</h2>

      <input
        value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="Your name"
      />

      <br /><br />

      <button onClick={handleSave}>Continue</button>
    </div>
  );
}