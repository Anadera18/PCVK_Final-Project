export const API_BASE = "/api";
export const ACCEPTED_TYPES = [
  "image/jpeg",
  "image/png",
  "image/bmp",
  "image/webp",
];

export const MAX_FILE_SIZE = 5 * 1024 * 1024;

// Keep the analysing screen visible long enough to read the scan steps.
export const ANALYSIS_MIN_MS = 4000;

export const MOCK_PREDICTIONS =
  import.meta.env.VITE_MOCK_PREDICTIONS === "true";
