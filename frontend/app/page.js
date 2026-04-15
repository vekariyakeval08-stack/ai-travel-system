"use client";

import { useSession, signIn } from "next-auth/react";
import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function Home() {
  const { data: session } = useSession();
  const router = useRouter();

  useEffect(() => {
    if (!session) return;

    const email = session.user.email;
    const storedName = localStorage.getItem(email);

    // ✅ New user → go name page
    if (!storedName) {
      router.push("/setup");
    } else {
      // ✅ Existing user → auto login
      localStorage.setItem("session_id", email);
      router.push("/chat");
    }
  }, [session]);

  return (
    <div style={{ textAlign: "center", marginTop: "100px" }}>
      <h1>🌍 AI Travel Assistant</h1>

      <button
        onClick={() => signIn("google")}
        style={{ padding: "10px 20px", marginTop: "20px" }}
      >
        Login with Google
      </button>
    </div>
  );
}