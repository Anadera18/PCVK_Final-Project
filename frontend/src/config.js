export const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";
export const ACCEPTED_TYPES = [
  "image/jpeg",
  "image/png",
  "image/bmp",
  "image/webp",
];

export const MAX_FILE_SIZE = 5 * 1024 * 1024;

// Keep the analysing screen visible long enough to read the scan steps.
export const ANALYSIS_MIN_MS = 4000;


