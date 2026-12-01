export const API_BASE = "/api";
export const ACCEPTED_TYPES = [
  "image/jpeg",
  "image/png",
  "image/bmp",
  "image/webp",
];

export const MAX_FILE_SIZE = 5 * 1024 * 1024;

export const LOW_CONFIDENCE_THRESHOLD = 0.55;
export const MOCK_PREDICTIONS =
  import.meta.env.VITE_MOCK_PREDICTIONS === "true";
