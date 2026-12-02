import {
  cancelDiscoveryRunApiV1DiscoveryRunsRunIdCancelPost,
  discoverNowApiV1TracksTrackIdDiscoverPost,
  getDiscoveryRunApiV1DiscoveryRunsRunIdGet,
  type DiscoveryRunHistoryRead,
  type DiscoveryRunRead,
} from "@kame/api-client";
import { defineStore } from "pinia";

export type DiscoveryProgress = {
  boards_checked?: number;
  jobs_found?: number;
  jobs_new?: number;
  linked?: number;
  unique_employers?: number;
  direct_apply_share?: number;
  largest_source_share?: number;
  source_concentration_warning?: boolean;
  paywall_rejected?: number;
};

export type DiscoveryPhase = "idle" | "searching" | "done" | "error";

const STORAGE_KEY = "kame.discovery.active";

function asProgress(value: unknown): DiscoveryProgress | null {
  if (!value || typeof value !== "object") return null;
  const row = value as Record<string, unknown>;
  return {
    boards_checked: Number(row.boards_checked ?? 0),
    jobs_found: Number(row.jobs_found ?? 0),
    jobs_new: Number(row.jobs_new ?? 0),
    linked: Number(row.linked ?? 0),
    unique_employers: Number(row.unique_employers ?? 0),
    direct_apply_share: Number(row.direct_apply_share ?? 0),
    largest_source_share: Number(row.largest_source_share ?? 0),
    source_concentration_warning: Boolean(row.source_concentration_warning),
    paywall_rejected: Number(row.paywall_rejected ?? 0),
  };
}

function isActiveStatus(status: string | null | undefined): boolean {
  return status === "queued" || status === "running";
}

type StoredActive = {
  runId: string;
  trackId: string;
  trackName: string;
};

function readStored(): StoredActive | null {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as StoredActive;
    if (!parsed?.runId || !parsed?.trackId) return null;
    return parsed;
  } catch {
    return null;
  }
}

function writeStored(value: StoredActive | null) {
  try {
    if (!value) sessionStorage.removeItem(STORAGE_KEY);
    else sessionStorage.setItem(STORAGE_KEY, JSON.stringify(value));
  } catch {
    // private mode: in-memory only
  }
}

export const useDiscoveryStore = defineStore("discovery", () => {
  const phase = ref<DiscoveryPhase>("idle");
  const progress = ref<DiscoveryProgress | null>(null);
  const runId = ref<string | null>(null);
  const trackId = ref<string | null>(null);
  const trackName = ref("");
  const errorMessage = ref<string | null>(null);
  const seconds = ref(0);
  const modalOpen = ref(false);

  let pollTimer: ReturnType<typeof setInterval> | null = null;
  let clockTimer: ReturnType<typeof setInterval> | null = null;
  let pollGeneration = 0;
  let onSettled: (() => void | Promise<void>) | null = null;

  const searching = computed(() => phase.value === "searching");
  // "New matches" for the user = newly linked to this search this run.
  // jobs_new is catalog inserts and stays 0 on re-runs even when we link more.
  const newCount = computed(() => Number(progress.value?.linked ?? 0));
  const bannerVisible = computed(() => searching.value && Boolean(runId.value && trackId.value));

  function clearTimers() {
    if (pollTimer) clearInterval(pollTimer);
    if (clockTimer) clearInterval(clockTimer);
    pollTimer = null;
    clockTimer = null;
  }

  function startClock() {
    if (clockTimer) clearInterval(clockTimer);
    seconds.value = 0;
    clockTimer = setInterval(() => {
      seconds.value += 1;
    }, 1000);
  }

  function persist() {
    if (runId.value && trackId.value && searching.value) {
      writeStored({
        runId: runId.value,
        trackId: trackId.value,
        trackName: trackName.value,
      });
    } else {
      writeStored(null);
    }
  }

  function applyRun(run: DiscoveryRunRead | DiscoveryRunHistoryRead | null | undefined) {
    if (!run) return;
    runId.value = String(run.id);
    progress.value = asProgress(run.progress) ?? progress.value;
    if (isActiveStatus(run.status)) {
      phase.value = "searching";
      persist();
      return;
    }
    if (run.status === "cancelled") {
      phase.value = "idle";
      errorMessage.value = null;
      clearTimers();
      writeStored(null);
      return;
    }
    if (run.status === "failed" || run.error) {
      phase.value = "error";
      errorMessage.value = run.error || "Search failed.";
      clearTimers();
      writeStored(null);
      return;
    }
    phase.value = "done";
    clearTimers();
    writeStored(null);
  }

  async function pollOnce(id: string, generation: number) {
    if (generation !== pollGeneration) return;
    try {
      const { data: latest } = await getDiscoveryRunApiV1DiscoveryRunsRunIdGet({
        path: { run_id: id },
        throwOnError: true,
      });
      if (generation !== pollGeneration) return;
      applyRun(latest);
      if (!isActiveStatus(latest?.status)) {
        await onSettled?.();
      }
    } catch {
      if (generation !== pollGeneration) return;
      phase.value = "error";
      errorMessage.value = "Could not read search progress.";
      clearTimers();
      writeStored(null);
    }
  }

  function watchRun(id: string) {
    clearTimers();
    pollGeneration += 1;
    const generation = pollGeneration;
    runId.value = id;
    phase.value = "searching";
    startClock();
    persist();
    void pollOnce(id, generation);
    pollTimer = setInterval(() => {
      void pollOnce(id, generation);
    }, 2000);
  }

  function setTrack(meta: { trackId: string; trackName?: string }) {
    trackId.value = meta.trackId;
    if (meta.trackName) trackName.value = meta.trackName;
  }

  function setOnSettled(fn: (() => void | Promise<void>) | null) {
    onSettled = fn;
  }

  async function start(apiError: (error: unknown) => string) {
    if (!trackId.value) return;
    modalOpen.value = true;
    phase.value = "searching";
    progress.value = null;
    errorMessage.value = null;
    startClock();
    persist();
    try {
      const { data } = await discoverNowApiV1TracksTrackIdDiscoverPost({
        path: { track_id: trackId.value },
        throwOnError: true,
      });
      applyRun(data);
      if (data && isActiveStatus(data.status)) {
        watchRun(String(data.id));
      } else {
        clearTimers();
        writeStored(null);
        await onSettled?.();
      }
    } catch (error) {
      phase.value = "error";
      errorMessage.value = apiError(error);
      clearTimers();
      writeStored(null);
    }
  }

  function adoptActiveHistoryRun(run: DiscoveryRunHistoryRead | null | undefined) {
    if (!run || !isActiveStatus(run.status)) return;
    if (runId.value === String(run.id) && phase.value === "searching") return;
    applyRun(run);
    watchRun(String(run.id));
  }

  async function restoreFromStorage() {
    const stored = readStored();
    if (!stored) return;
    trackId.value = stored.trackId;
    trackName.value = stored.trackName;
    runId.value = stored.runId;
    phase.value = "searching";
    watchRun(stored.runId);
  }

  async function stop() {
    if (!runId.value) return;
    try {
      const { data } = await cancelDiscoveryRunApiV1DiscoveryRunsRunIdCancelPost({
        path: { run_id: runId.value },
        throwOnError: true,
      });
      applyRun(data);
      phase.value = "idle";
      modalOpen.value = false;
      clearTimers();
      writeStored(null);
      await onSettled?.();
    } catch {
      errorMessage.value = "Could not stop the search.";
      phase.value = "error";
      modalOpen.value = true;
    }
  }

  function openModal() {
    modalOpen.value = true;
  }

  function closeModal() {
    modalOpen.value = false;
  }

  return {
    phase,
    progress,
    runId,
    trackId,
    trackName,
    errorMessage,
    seconds,
    modalOpen,
    searching,
    newCount,
    bannerVisible,
    setTrack,
    setOnSettled,
    start,
    adoptActiveHistoryRun,
    restoreFromStorage,
    stop,
    openModal,
    closeModal,
    applyRun,
  };
});
