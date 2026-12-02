const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options) {
  let res;
  try {
    res = await fetch(BASE + path, options);
  } catch {
    throw new Error("Cannot reach the backend. Is it running on " + BASE + "?");
  }
  if (!res.ok) {
    let msg = "Request failed (" + res.status + ")";
    try {
      const data = await res.json();
      if (typeof data.detail === "string") msg = data.detail;
    } catch {}
    throw new Error(msg);
  }
  return res.json();
}

export const getDashboard = () => request("/api/dashboard");
export const getForecast = () => request("/api/forecast");
export const getInsights = () => request("/api/insights", { method: "POST" });
export const clearData = () => request("/api/data", { method: "DELETE" });
export const uploadCsv = (file) => {
  const form = new FormData();
  form.append("file", file);
  return request("/api/upload", { method: "POST", body: form });
};
