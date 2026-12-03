export type NeedsYouKindFilter = "all" | "application" | "draft" | "safety" | "reply";

type TileHue = "sky" | "violet" | "blue" | "yellow" | "mint";

export type NeedsYouItemLike = {
  kind: string;
  title: string;
  detail: string;
  href: string;
  created_at?: string | null;
};

const KIND_TO_FILTER: Record<string, NeedsYouKindFilter> = {
  apply_checkpoint: "application",
  tailoring_review: "draft",
  risk_review: "safety",
  proposal: "reply",
};

function urgencyRank(detail: string): number {
  if (/^risk\s+red/i.test(detail)) return 0;
  if (/^risk\s+yellow/i.test(detail)) return 1;
  if (/^checkpoint:/i.test(detail)) return 2;
  return 3;
}

/** Shared labels, icons, and sorting for Needs-you surfaces. */
export function useNeedsYouPresentation() {
  const { t } = useI18n();

  const filterItems = computed(() => [
    { value: "all", label: t("needsYou.filterAll") },
    { value: "application", label: t("needsYou.filterApplication") },
    { value: "draft", label: t("needsYou.filterDraft") },
    { value: "safety", label: t("needsYou.filterSafety") },
    { value: "reply", label: t("needsYou.filterReply") },
  ]);

  function bucket(kind: string): NeedsYouKindFilter {
    return KIND_TO_FILTER[kind] ?? "application";
  }

  function kindLabel(kind: string): string {
    const key = bucket(kind);
    if (key === "application") return t("needsYou.kindApplication");
    if (key === "draft") return t("needsYou.kindDraft");
    if (key === "safety") return t("needsYou.kindSafety");
    if (key === "reply") return t("needsYou.kindReply");
    return t("needsYou.kindDecision");
  }

  function detailText(detail: string): string {
    const risk = detail.match(/^risk\s+(red|yellow)$/i);
    if (risk) return risk[1]!.toLowerCase() === "red" ? t("jobs.highRisk") : t("jobs.caution");
    if (/^checkpoint:/i.test(detail)) return t("needsYou.checkpointDetail");
    return detail;
  }

  function iconName(detail: string, kind: string): string {
    if (/^risk\s+red/i.test(detail)) return "ph:warning-circle";
    if (/^risk\s+yellow/i.test(detail)) return "ph:shield-warning";
    if (/^checkpoint:/i.test(detail)) return "ph:hand-pointing";
    if (kind === "tailoring_review") return "ph:pencil-line";
    if (kind === "proposal") return "ph:chat-circle-dots";
    return "ph:clipboard-text";
  }

  function tileHue(detail: string, kind: string): TileHue {
    if (/^risk\s+red/i.test(detail)) return "yellow";
    if (/^risk\s+yellow/i.test(detail)) return "blue";
    if (kind === "proposal") return "mint";
    if (kind === "tailoring_review") return "violet";
    return "sky";
  }

  function sortItems(items: NeedsYouItemLike[]): NeedsYouItemLike[] {
    return [...items].sort((a, b) => {
      const ua = urgencyRank(a.detail);
      const ub = urgencyRank(b.detail);
      if (ua !== ub) return ua - ub;
      const ta = a.created_at ? Date.parse(a.created_at) : 0;
      const tb = b.created_at ? Date.parse(b.created_at) : 0;
      return tb - ta;
    });
  }

  function filterByKind(items: NeedsYouItemLike[], filter: NeedsYouKindFilter) {
    if (filter === "all") return items;
    return items.filter((item) => bucket(item.kind) === filter);
  }

  return {
    filterItems,
    bucket,
    kindLabel,
    detailText,
    iconName,
    tileHue,
    sortItems,
    filterByKind,
  };
}
