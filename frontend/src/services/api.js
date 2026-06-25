import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";
const TOKEN_KEY = "rivyou_token";
const USER_KEY = "rivyou_user";

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function getApiError(error) {
  const data = error?.response?.data;

  if (!data) {
    return "Unable to reach the server. Check that the Django backend is running.";
  }

  if (typeof data === "string") {
    return data;
  }

  if (data.detail) {
    return data.detail;
  }

  if (data.error) {
    return data.error;
  }

  const firstFieldError = Object.values(data).flat().find(Boolean);
  return firstFieldError || "Something went wrong. Please try again.";
}

export const storage = {
  tokenKey: TOKEN_KEY,
  userKey: USER_KEY,
  getToken: () => localStorage.getItem(TOKEN_KEY),
  getUser: () => {
    const rawUser = localStorage.getItem(USER_KEY);
    return rawUser ? JSON.parse(rawUser) : null;
  },
  setSession: ({ token, user }) => {
    localStorage.setItem(TOKEN_KEY, token);
    if (user) {
      localStorage.setItem(USER_KEY, JSON.stringify(user));
    }
  },
  clearSession: () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  },
};

export const authApi = {
  login: (credentials) => api.post("/auth/login", credentials),
  register: (payload) => api.post("/auth/register", payload),
  logout: () => api.post("/auth/logout"),
};

export const productApi = {
  search: ({ query, category }) =>
    api.get("/products/search", {
      params: {
        q: query,
        ...(category ? { category } : {}),
      },
    }),
  details: (id) => api.get(`/products/${id}`),
  byCategory: (category) => api.get(`/products/category/${encodeURIComponent(category)}`),
};
