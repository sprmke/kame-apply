import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";
import { FnButton } from "../src";

describe("FnButton", () => {
  it("renders its slot and defaults to the quiet tone", () => {
    const w = mount(FnButton, { slots: { default: "Save" } });
    expect(w.text()).toBe("Save");
    expect(w.classes()).toContain("bg-surface");
  });

  it("uses the brand fill for the primary tone", () => {
    const w = mount(FnButton, { props: { tone: "primary" }, slots: { default: "Apply" } });
    expect(w.classes()).toContain("bg-primary-500");
  });

  it("renders the outlined secondary tone", () => {
    const w = mount(FnButton, { props: { tone: "secondary" }, slots: { default: "Cancel" } });
    expect(w.classes()).toContain("border-primary-500");
    expect(w.classes()).toContain("text-primary-500");
  });
});

describe("FnButton link-style actions", () => {
  it("renders the ghost tone as an outline, not a text link", () => {
    const w = mount(FnButton, { props: { tone: "ghost" }, slots: { default: "Strengthen" } });
    expect(w.classes()).toContain("border-primary-500");
    expect(w.classes()).toContain("text-primary-500");
    expect(w.classes()).not.toContain("text-primary-700");
  });

  it("keeps icon-only ghost buttons borderless", () => {
    const w = mount(FnButton, {
      props: { tone: "ghost", iconOnly: true },
      slots: { default: "…" },
    });
    expect(w.classes()).toContain("border-0");
    expect(w.classes()).toContain("text-primary-700");
  });
});
