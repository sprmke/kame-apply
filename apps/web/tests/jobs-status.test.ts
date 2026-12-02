import { describe, expect, it } from "vitest";
import { statusFromQuery } from "../app/lib/jobs-status";

describe("statusFromQuery", () => {
  it("keeps known Jobs status values", () => {
    expect(statusFromQuery("new")).toBe("new");
    expect(statusFromQuery("shortlisted")).toBe("shortlisted");
    expect(statusFromQuery("applied")).toBe("applied");
    expect(statusFromQuery("")).toBe("");
  });

  it("falls back for unknown or missing values", () => {
    expect(statusFromQuery("hidden")).toBe("");
    expect(statusFromQuery(undefined)).toBe("");
    expect(statusFromQuery(["new", "applied"])).toBe("new");
    expect(statusFromQuery(12)).toBe("");
  });
});
