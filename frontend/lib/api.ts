const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
let accessToken: string | null = null;

export function setAccessToken(token: string | null) { accessToken = token; }
export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) { super(message); this.status = status; }
}
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  if (accessToken) headers.set("Authorization", `Bearer ${accessToken}`);
  const response = await fetch(`${API_URL}${path}`, { ...init, headers, credentials: "include", cache: "no-store" });
  const raw = await response.text();
  let data: unknown = null;
  try { data = raw ? JSON.parse(raw) : null; } catch { data = raw; }
  if (!response.ok) {
    const message = typeof data === "object" && data && "detail" in data ? String((data as {detail: unknown}).detail) : `Request failed (${response.status})`;
    throw new ApiError(message, response.status);
  }
  return data as T;
}