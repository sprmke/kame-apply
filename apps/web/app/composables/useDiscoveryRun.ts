import type { DiscoveryRunHistoryRead } from "@kame/api-client";
import type { ComputedRef, Ref } from "vue";
import { useDiscoveryStore } from "~/stores/discovery";

type TrackId = Ref<string> | ComputedRef<string>;
type LastRun = Ref<DiscoveryRunHistoryRead | null> | ComputedRef<DiscoveryRunHistoryRead | null>;

/**
 * Matches-page adapter over the workspace discovery store.
 * Polling lives in the store so progress survives route changes.
 */
export function useDiscoveryRun(options: {
  trackId: TrackId;
  trackName?: Ref<string> | ComputedRef<string>;
  lastRun: LastRun;
  onSettled?: () => void | Promise<void>;
}) {
  const store = useDiscoveryStore();

  watch(
    () => options.trackId.value,
    (id) => {
      store.setTrack({
        trackId: id,
        trackName: options.trackName?.value,
      });
    },
    { immediate: true },
  );

  watch(
    () => options.trackName?.value,
    (name) => {
      if (name) store.setTrack({ trackId: options.trackId.value, trackName: name });
    },
  );

  store.setOnSettled(options.onSettled ?? null);
  onUnmounted(() => {
    // Keep polling after leave; only drop the page-specific settle hook.
    store.setOnSettled(null);
  });

  watch(
    () => options.lastRun.value,
    (run) => {
      if (!run) return;
      if (run.status === "queued" || run.status === "running") {
        store.adoptActiveHistoryRun(run);
        return;
      }
      if (store.phase === "searching" && store.runId && String(run.id) === store.runId) {
        store.applyRun(run);
      }
    },
    { immediate: true },
  );

  return {
    phase: computed(() => store.phase),
    progress: computed(() => store.progress),
    runId: computed(() => store.runId),
    errorMessage: computed(() => store.errorMessage),
    seconds: computed(() => store.seconds),
    sheetOpen: computed({
      get: () => store.modalOpen,
      set: (value: boolean) => {
        store.modalOpen = value;
      },
    }),
    searching: computed(() => store.searching),
    newCount: computed(() => store.newCount),
    start: (apiError: (error: unknown) => string) => store.start(apiError),
    openSheet: () => store.openModal(),
    closeSheet: () => store.closeModal(),
    stop: () => store.stop(),
    adoptActiveHistoryRun: () => store.adoptActiveHistoryRun(options.lastRun.value),
  };
}
