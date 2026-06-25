import { createContext, useContext, useMemo, useState } from "react";
import { authApi, getApiError, storage } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(storage.getToken());
  const [user, setUser] = useState(storage.getUser());

  const login = async ({ username, password }) => {
    try {
      const { data } = await authApi.login({ username, password });
      const sessionUser = data.user || { username };
      storage.setSession({ token: data.token, user: sessionUser });
      setToken(data.token);
      setUser(sessionUser);
      return sessionUser;
    } catch (error) {
      throw new Error(getApiError(error));
    }
  };

  const register = async ({ username, email, password }) => {
    try {
      const { data } = await authApi.register({ username, email, password });
      const sessionUser = data.user || { id: data.id, username: data.username || username };
      storage.setSession({ token: data.token, user: sessionUser });
      setToken(data.token);
      setUser(sessionUser);
      return sessionUser;
    } catch (error) {
      throw new Error(getApiError(error));
    }
  };

  const logout = async () => {
    try {
      if (storage.getToken()) {
        await authApi.logout();
      }
    } catch {
      // Local logout should still complete if token blacklist fails or the token expired.
    } finally {
      storage.clearSession();
      setToken(null);
      setUser(null);
    }
  };

  const value = useMemo(
    () => ({
      token,
      user,
      isAuthenticated: Boolean(token),
      login,
      register,
      logout,
    }),
    [token, user],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return context;
}
