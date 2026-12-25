export interface KeywordMatch {
  score: number | null;
  matched: string[];
  missing_required: string[];
  missing_optional: string[];
  questions: string[];
}
export interface Analysis {
  score: number;
  summary: string;
  strengths: string[];
  gaps: string[];
  rewrites: { before: string; after: string; reason: string }[];
  questions: { question: string; what_a_good_answer_covers: string }[];
  study_plan: string[];
}
export interface Result { keywords: KeywordMatch; ai: Analysis | null; ai_error: string | null }

async function request<T>(url: string, init: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === 'string' ? body.detail : 'Check that both texts have at least 30 characters.');
  }
  return response.json();
}

export function extractText(file: File) {
  const form = new FormData();
  form.append('file', file);
  return request<{ text: string }>('/api/extract', { method: 'POST', body: form });
}

export function analyse(resume: string, job: string, apiKey: string) {
  return request<Result>('/api/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...(apiKey && { 'X-API-Key': apiKey }) },
    body: JSON.stringify({ resume, job }),
  });
}
