/** Group board rows by the calendar day they were linked to a search. */

export type FoundDayKey = "today" | "yesterday" | string;

export function foundDayKey(iso: string | null | undefined, now = new Date()): FoundDayKey {
  if (!iso) return "unknown";
  const found = new Date(iso);
  if (Number.isNaN(found.getTime())) return "unknown";

  const startToday = new Date(now);
  startToday.setHours(0, 0, 0, 0);
  const startFound = new Date(found);
  startFound.setHours(0, 0, 0, 0);
  const diffDays = Math.round((startToday.getTime() - startFound.getTime()) / 86_400_000);

  if (diffDays === 0) return "today";
  if (diffDays === 1) return "yesterday";
  const y = startFound.getFullYear();
  const m = String(startFound.getMonth() + 1).padStart(2, "0");
  const d = String(startFound.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

export function groupByFoundDay<T extends { found_at?: string | null; created_at?: string | null }>(
  rows: T[],
  now = new Date(),
): { key: FoundDayKey; rows: T[] }[] {
  const buckets = new Map<FoundDayKey, T[]>();
  for (const row of rows) {
    const key = foundDayKey(row.found_at ?? row.created_at, now);
    const list = buckets.get(key);
    if (list) list.push(row);
    else buckets.set(key, [row]);
  }
  const rank = (key: FoundDayKey) => {
    if (key === "today") return 0;
    if (key === "yesterday") return 1;
    if (key === "unknown") return 9_999;
    return 2;
  };
  return [...buckets.entries()]
    .sort((a, b) => {
      const ra = rank(a[0]);
      const rb = rank(b[0]);
      if (ra !== rb) return ra - rb;
      return a[0] < b[0] ? 1 : -1;
    })
    .map(([key, groupRows]) => ({ key, rows: groupRows }));
}
