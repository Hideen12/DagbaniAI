/**
 * API base URL for reuse across the app.
 * Must match the backend server (e.g. FastAPI) so audio and API share the same origin.
 */
export const API_BASE_URL =
  import.meta.env?.VITE_API_BASE_URL ?? "http://localhost:8000";

/**
 * Builds a full URL for an audio file path returned by the API.
 * - Returns null if path is missing or empty.
 * - Returns path unchanged if it already starts with http:// or https://.
 * - Otherwise builds a full URL as API_BASE_URL + path (with a single / between base and path).
 */
export function getAudioFileUrl(path: string | null | undefined): string | null {
  if (path == null || path === "") return null;
  const trimmed = path.trim();
  if (trimmed === "") return null;
  if (trimmed.startsWith("http://") || trimmed.startsWith("https://"))
    return trimmed;
  const normalized = trimmed.replace(/^\.?\/*/, "");
  const base = API_BASE_URL.replace(/\/$/, "");
  return `${base}/${normalized}`;
}
