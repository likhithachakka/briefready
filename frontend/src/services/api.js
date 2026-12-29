const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/+$/, "");

/**
 * Fetch backend health & configuration status without exposing secrets.
 */
export async function checkBackendHealth() {
  const response = await fetch(`${API_BASE}/api/health`, {
    method: "GET",
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    throw new Error("Backend health check failed.");
  }
  return response.json();
}

/**
 * Submit a raw client request to POST /api/analyze.
 * Maps HTTP and network errors into friendly, readable messages.
 */
export async function analyzeClientBrief(clientMessage) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 65000);

  try {
    const response = await fetch(`${API_BASE}/api/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify({ client_message: clientMessage }),
      signal: controller.signal,
    });

    let payload = null;
    try {
      payload = await response.json();
    } catch {
      payload = null;
    }

    if (!response.ok) {
      const isProxyDown =
        !payload && [500, 502, 503, 504].includes(response.status);
      const errMessage =
        payload?.error ||
        (isProxyDown
          ? "Could not reach the BriefReady backend server. Make sure FastAPI is running on http://127.0.0.1:8000 (or check VITE_API_BASE_URL in frontend/.env)."
          : `Request failed (status ${response.status}). Please try again in a moment.`);
      const error = new Error(errMessage);
      error.code = payload?.code || (isProxyDown ? "BACKEND_UNREACHABLE" : "REQUEST_FAILED");
      error.status = response.status;
      throw error;
    }

    if (!payload || !payload.original_request || !payload.verification_summary) {
      const error = new Error(
        "The server returned an unexpected response format. Please try analyzing again."
      );
      error.code = "MALFORMED_RESPONSE";
      throw error;
    }

    return payload;
  } catch (err) {
    if (err.name === "AbortError") {
      const timeoutError = new Error(
        "The analysis request took too long and timed out. Please try again."
      );
      timeoutError.code = "CLIENT_TIMEOUT";
      throw timeoutError;
    }
    if (err instanceof TypeError && /fetch/i.test(err.message)) {
      const netError = new Error(
        "Could not connect to the BriefReady backend API. Make sure the FastAPI server is running and reachable."
      );
      netError.code = "NETWORK_ERROR";
      throw netError;
    }
    throw err;
  } finally {
    clearTimeout(timeoutId);
  }
}
