// Thin client for the FastAPI backend. Every function throws an Error with a readable message.
async function call(path, body) {
  let res;
  try {
    res = await fetch(path, body === undefined ? {} : {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error("Cannot reach the simulation server. Check that the backend is running on port 8000.");
  }
  let data = null;
  try { data = await res.json(); } catch { /* non-JSON error body */ }
  if (!res.ok) {
    const detail = data && data.detail;
    const msg = typeof detail === "string" ? detail : Array.isArray(detail) ? detail.map((d) => d.msg).join("; ") : `Server error (${res.status})`;
    throw new Error(msg);
  }
  return data;
}

export const getModel = () => call("/api/model");
export const simulate = (params) => call("/api/simulate", { params });
export const runPresets = () => call("/api/scenarios/presets", {});
export const rankScenarios = (scenarios) => call("/api/scenarios/rank", { scenarios });
export const runSensitivity = (params, parameters, delta_pct) => call("/api/sensitivity", { params, parameters, delta_pct });
