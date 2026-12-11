
import {
  createContext,
  useContext,
  useEffect,
  useState
} from "react";

import api, { setAccessToken } from "../api/client";

const AuthContext = createContext(null);

let refreshPromise = null;

function refreshSession() {
  if (!refreshPromise) {
    refreshPromise = api
      .post("/auth/refresh")
      .finally(() => {
        refreshPromise = null;
      });
  }

  return refreshPromise;
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  function applySession(data) {
    setAccessToken(data.access_token);
    setUser(data.user);
  }

  function clearSession() {
    setAccessToken(null);
    setUser(null);
  }

  useEffect(() => {
    let active = true;

    refreshSession()
      .then(({ data }) => {
        if (active) {
          applySession(data);
        }
      })
      .catch(() => {
        if (active) {
          clearSession();
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  async function login(email, password) {
    const { data } = await api.post("/auth/login", {
      email,
      password
    });

    applySession(data);

    return data.user;
  }

  async function renew() {
    try {
      const { data } = await refreshSession();
      applySession(data);
    } catch (error) {
      clearSession();
      throw error;
    }
  }

  async function logout() {
    await api.post("/auth/logout");
    clearSession();
  }

  useEffect(() => {
    if (!user) return;

    const timer = setInterval(() => {
      renew().catch(() => {});
    }, 12 * 60 * 1000);

    return () => clearInterval(timer);
  }, [user?.id]);

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        logout,
        renew
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
