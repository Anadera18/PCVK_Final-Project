import { API_BASE, MOCK_PREDICTIONS } from "./config";

export async function getMotifs() {
  const response = await fetch(API_BASE + "/motifs");
  if (!response.ok) throw new Error("Could not load motif information.");
  return response.json();
}

export async function predictImage(file) {
  if (MOCK_PREDICTIONS) {
    await new Promise((r) => setTimeout(r, 800));
    return {
      predictions: [
        { label: "megamendung", probability: 0.78 },
        { label: "kawung", probability: 0.14 },
        { label: "ceplok", probability: 0.08 },
      ],
      images: {},
      feature_length: 114,
    };
  }
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(API_BASE + "/predict", {
    method: "POST",
    body: form,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(
      body.detail || "Could not analyse this image. Please try again.",
    );
  }
  return res.json();
}
