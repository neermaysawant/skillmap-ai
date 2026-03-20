// api.js
// All backend calls live here. Components never call fetch() directly.

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function analyzeProfile(resumeFile, jdText) {
  const form = new FormData();
  form.append("resume", resumeFile);
  form.append("jd_text", jdText);

  const res = await fetch(`${BASE_URL}/analyze`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Unknown server error" }));
    throw new Error(err.detail || `Server returned ${res.status}`);
  }

  return res.json();
}

export async function fetchCatalog() {
  const res = await fetch(`${BASE_URL}/catalog`);
  if (!res.ok) throw new Error("Failed to load course catalog");
  return res.json();
}
