import { describe, expect, it } from "vitest";
import { foundDayKey, groupByFoundDay } from "../app/lib/jobs-found";

function localDay(year: number, month: number, day: number, hour = 12): Date {
  return new Date(year, month - 1, day, hour, 0, 0, 0);
}

describe("foundDayKey", () => {
  const now = localDay(2026, 11, 20);

  it("labels today and yesterday", () => {
    expect(foundDayKey(localDay(2026, 11, 20, 8).toISOString(), now)).toBe("today");
    expect(foundDayKey(localDay(2026, 11, 19, 8).toISOString(), now)).toBe("yesterday");
  });

  it("falls back for missing values", () => {
    expect(foundDayKey(undefined, now)).toBe("unknown");
    expect(foundDayKey("not-a-date", now)).toBe("unknown");
  });
});

describe("groupByFoundDay", () => {
  it("orders today before older days", () => {
    const now = localDay(2026, 11, 20);
    const older = localDay(2026, 11, 18);
    const groups = groupByFoundDay(
      [
        { id: "a", found_at: older.toISOString() },
        { id: "b", found_at: localDay(2026, 11, 20, 10).toISOString() },
        { id: "c", found_at: localDay(2026, 11, 19, 10).toISOString() },
      ],
      now,
    );
    const olderKey = `${older.getFullYear()}-${String(older.getMonth() + 1).padStart(2, "0")}-${String(older.getDate()).padStart(2, "0")}`;
    expect(groups.map((g) => g.key)).toEqual(["today", "yesterday", olderKey]);
  });
});
