
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  useParams
} from "react-router-dom";

import {
  AuthProvider,
  useAuth
} from "./context/AuthContext";

import ProtectedRoute from "./components/ProtectedRoute";

import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";

import "./App.css";

function RoleDashboard() {
  const { role } = useParams();
  const { user } = useAuth();

  if (role !== user.role) {
    return <Navigate to="/unauthorized" replace />;
  }

  return <Dashboard />;
}

function Home() {
  const { user, loading } = useAuth();

  if (loading) {
    return <p className="loading">Loading...</p>;
  }

  return (
    <Navigate
      to={
        user
          ? `/dashboard/${user.role}`
          : "/login"
      }
      replace
    />
  );
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<Home />} />

          <Route path="/login" element={<Login />} />

          <Route
            path="/dashboard/:role"
            element={
              <ProtectedRoute>
                <RoleDashboard />
              </ProtectedRoute>
            }
          />

          <Route
            path="/unauthorized"
            element={
              <main className="dashboard-main">
                <h1>403 — Access denied</h1>
                <p>
                  You do not have permission
                  to access this dashboard.
                </p>
                <a href="/">Return to your dashboard</a>
              </main>
            }
          />

          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
