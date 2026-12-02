/** Allowed Jobs board status chips (synced with `?status=`). */
export const JOBS_STATUS_VALUES = new Set(["", "new", "shortlisted", "applied"]);

/** Normalize a route query value into a Jobs status chip value. */
export function statusFromQuery(raw: unknown): string {
  const value = Array.isArray(raw) ? raw[0] : raw;
  const normalized = typeof value === "string" ? value : "";
  return JOBS_STATUS_VALUES.has(normalized) ? normalized : "";
}
