/** Maps search color_hue (1–8) to Saasto icon-tile hues. */
const TILE_HUES = ["sky", "violet", "blue", "yellow", "mint", "violet", "blue", "yellow"] as const;

export type TrackTileHue = (typeof TILE_HUES)[number];

export function trackTileHue(colorHue: number | undefined | null): TrackTileHue {
  const n = Math.min(8, Math.max(1, colorHue || 1));
  return TILE_HUES[n - 1]!;
}

export function trackIconName(icon: string | undefined | null): string {
  if (!icon?.trim()) return "ph:magnifying-glass";
  if (icon.includes(":")) return icon;
  return `ph:${icon}`;
}
