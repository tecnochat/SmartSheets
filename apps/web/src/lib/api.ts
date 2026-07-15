/** URL base del backend.
 * Lee NEXT_PUBLIC_API_URL (variable de Railway/producción) o usa localhost como fallback. */
export const API_BASE = (typeof process !== "undefined" && process.env?.NEXT_PUBLIC_API_URL) || "http://localhost:8000";

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let message = `Error ${res.status}`;
    try {
      const errorBody = await res.json();
      message = errorBody.message || errorBody.error || message;
    } catch {
      // ignore
    }
    throw new ApiError(message, res.status);
  }
  return res.json();
}

export interface SendMessageResponse {
  response: string;
  timestamp?: string;
}

export async function sendMessage(text: string): Promise<SendMessageResponse> {
  return request<SendMessageResponse>("/api/chat", {
    method: "POST",
    body: JSON.stringify({ message: text }),
  });
}
