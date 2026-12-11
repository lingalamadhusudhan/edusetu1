
import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";

import {
  GraduationCap,
  ShieldCheck,
  Eye,
  EyeOff
} from "lucide-react";

import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login, user, loading } = useAuth();

  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();

    setBusy(true);
    setError("");

    try {
      const account = await login(email, password);

      navigate(`/dashboard/${account.role}`, {
        replace: true
      });

    } catch (err) {
      setError(
        err.response?.status === 401
          ? "Invalid email or password."
          : "Unable to sign in. Please try again."
      );
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return <p className="loading">Loading EduSetu...</p>;
  }

  if (user) {
    return (
      <Navigate
        to={`/dashboard/${user.role}`}
        replace
      />
    );
  }

  return (
    <div className="login-layout">
      <header className="brand-header">
        <GraduationCap size={36} />

        <div>
          <h2>EduSetu</h2>
          <small>
            Integrated Education Management System
          </small>
        </div>
      </header>

      <main className="login-main">
        <form
          className="login-card"
          onSubmit={handleSubmit}
        >
          <ShieldCheck size={52} color="#123b70" />

          <h1>Welcome to EduSetu</h1>

          <p>Sign in to your education portal</p>

          {error && (
            <div role="alert" className="error">
              {error}
            </div>
          )}

          <label htmlFor="email">Email address</label>

          <input
            id="email"
            type="email"
            value={email}
            autoComplete="username"
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Enter your email"
            required
          />

          <label htmlFor="password">Password</label>

          <div className="password-field">
            <input
              id="password"
              type={showPassword ? "text" : "password"}
              value={password}
              autoComplete="current-password"
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              required
            />

            <button
              type="button"
              className="password-toggle"
              aria-label={
                showPassword
                  ? "Hide password"
                  : "Show password"
              }
              onClick={() => setShowPassword(!showPassword)}
            >
              {showPassword ? <EyeOff /> : <Eye />}
            </button>
          </div>

          <button
            className="primary-button"
            type="submit"
            disabled={busy}
          >
            {busy ? "Signing in..." : "Sign in securely"}
          </button>

          <small>
            Contact your institution administrator
            for account assistance.
          </small>
        </form>
      </main>

      <footer>
        EduSetu — Connecting Education. Empowering Futures.
      </footer>
    </div>
  );
}
