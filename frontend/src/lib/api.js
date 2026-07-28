import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND_URL}/api`;

export const api = axios.create({ baseURL: API });

api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem("kc_token");
  if (token) cfg.headers.Authorization = `Bearer ${token}`;
  return cfg;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && !err.config?.url?.includes("/auth/")) {
      localStorage.removeItem("kc_token");
      localStorage.removeItem("kc_user");
      if (window.location.pathname !== "/auth") window.location.href = "/auth";
    }
    return Promise.reject(err);
  }
);

export const assetUrl = (path) => `${BACKEND_URL}${path.startsWith("/") ? path : `/${path}`}`;
