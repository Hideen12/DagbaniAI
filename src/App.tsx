import { useState } from "react";
import { ModeratorDashboard } from "./components/ModeratorDashboard";
import { SubmissionHistory } from "./components/SubmissionHistory";
import { API_BASE_URL } from "./utils/api";

export function App() {
  const [token, setToken] = useState("");
  const [view, setView] = useState<"login" | "moderator" | "history">("login");
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [mySubmissions, setMySubmissions] = useState<
    { id: number; dagbani_text: string; english_translation?: string | null; audio_file_path?: string | null; status: string; created_at: string }[]
  >([]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    const form = e.target as HTMLFormElement;
    const username = (form.elements.namedItem("username") as HTMLInputElement)?.value?.trim();
    const password = (form.elements.namedItem("password") as HTMLInputElement)?.value;
    if (!username || !password) return;
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail ?? "Login failed");
      }
      const data = await res.json();
      setToken(data.access_token);
      setView("moderator");
    } catch (err) {
      alert(err instanceof Error ? err.message : "Login failed");
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    const form = e.target as HTMLFormElement;
    const email = (form.elements.namedItem("email") as HTMLInputElement)?.value?.trim();
    const username = (form.elements.namedItem("username") as HTMLInputElement)?.value?.trim();
    const password = (form.elements.namedItem("password") as HTMLInputElement)?.value;
    const full_name = (form.elements.namedItem("full_name") as HTMLInputElement)?.value?.trim() || undefined;
    if (!email || !username || !password) return;
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email,
          username,
          password,
          full_name: full_name || null,
          role: "teacher",
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail ?? "Registration failed");
      }
      setAuthMode("login");
      alert("Account created. Please log in with your username and password.");
    } catch (err) {
      alert(err instanceof Error ? err.message : "Registration failed");
    }
  };

  const loadMySubmissions = async () => {
    if (!token) return;
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/submissions/`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) throw new Error("Failed to load");
      const data = await res.json();
      setMySubmissions(data);
      setView("history");
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to load submissions");
    }
  };

  if (view === "login" || !token) {
    return (
      <div style={{ padding: 24, maxWidth: 400, margin: "0 auto" }}>
        <h1>Dagbani AI</h1>
        <p style={{ fontSize: 14, color: "#666", marginBottom: 16 }}>
          Use the username and password you set when registering, or credentials provided by your backend (e.g. from a seed script).
        </p>
        {authMode === "login" ? (
          <form onSubmit={handleLogin}>
            <div style={{ marginBottom: 8 }}>
              <input name="username" placeholder="Username" required autoComplete="username" style={{ width: "100%", padding: 8 }} />
            </div>
            <div style={{ marginBottom: 8 }}>
              <input name="password" type="password" placeholder="Password" required autoComplete="current-password" style={{ width: "100%", padding: 8 }} />
            </div>
            <button type="submit" style={{ padding: "8px 16px" }}>Login</button>
          </form>
        ) : (
          <form onSubmit={handleRegister}>
            <div style={{ marginBottom: 8 }}>
              <input name="email" type="email" placeholder="Email" required autoComplete="email" style={{ width: "100%", padding: 8 }} />
            </div>
            <div style={{ marginBottom: 8 }}>
              <input name="username" placeholder="Username" required autoComplete="username" style={{ width: "100%", padding: 8 }} />
            </div>
            <div style={{ marginBottom: 8 }}>
              <input name="password" type="password" placeholder="Password" required autoComplete="new-password" style={{ width: "100%", padding: 8 }} />
            </div>
            <div style={{ marginBottom: 8 }}>
              <input name="full_name" placeholder="Full name (optional)" autoComplete="name" style={{ width: "100%", padding: 8 }} />
            </div>
            <button type="submit" style={{ padding: "8px 16px" }}>Register</button>
          </form>
        )}
        <p style={{ marginTop: 12, fontSize: 14 }}>
          {authMode === "login" ? (
            <>No account? <button type="button" onClick={() => setAuthMode("register")} style={{ background: "none", border: "none", color: "blue", cursor: "pointer", textDecoration: "underline", padding: 0 }}>Register</button></>
          ) : (
            <>Already have an account? <button type="button" onClick={() => setAuthMode("login")} style={{ background: "none", border: "none", color: "blue", cursor: "pointer", textDecoration: "underline", padding: 0 }}>Login</button></>
          )}
        </p>
      </div>
    );
  }

  return (
    <div style={{ padding: 24 }}>
      <nav style={{ marginBottom: 16, display: "flex", gap: 12 }}>
        <button type="button" onClick={() => setView("moderator")}>Moderator</button>
        <button type="button" onClick={loadMySubmissions}>My submissions</button>
        <button type="button" onClick={() => setToken("")}>Logout</button>
      </nav>
      {view === "moderator" && <ModeratorDashboard token={token} />}
      {view === "history" && <SubmissionHistory submissions={mySubmissions} />}
    </div>
  );
}
