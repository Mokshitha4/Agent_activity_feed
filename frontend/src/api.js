const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

async function request(path, params = {}) {
  const url = new URL(path, API_BASE);
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      url.searchParams.set(key, value);
    }
  });

  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Request to ${path} failed with status ${response.status}`);
  }
  return response.json();
}

export function getActions(params = {}) {
  return request("/actions", params);
}

export function getMetrics() {
  return request("/metrics");
}

export function getCalendar() {
  return request("/calendar");
}

export function getSummary() {
  return request("/summary");
}
