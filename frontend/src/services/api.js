import axios from "axios";

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  timeout: 120000,
  headers: {
    "Content-Type": "application/json",
  },
});

API.interceptors.response.use(
  (response) => response,
  async (error) => {
    const config = error.config;

    if (
      config &&
      !config._retry &&
      (!error.response || error.response.status >= 500)
    ) {
      config._retry = true;

      await new Promise((resolve) => setTimeout(resolve, 3000));

      return API(config);
    }

    return Promise.reject(error);
  }
);

export default API;