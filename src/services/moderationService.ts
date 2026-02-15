import { API_BASE_URL } from "../utils/api";

export type SubmissionStatus = "pending" | "approved" | "rejected";

export interface Submission {
  id: number;
  submitter_id: number;
  dagbani_text: string;
  english_translation: string | null;
  pronunciation_notes: string | null;
  grammar_notes: string | null;
  audio_file_path: string | null;
  status: SubmissionStatus;
  created_at: string;
  updated_at: string | null;
}

export interface ReviewPayload {
  submission_id: number;
  status: SubmissionStatus;
  review_notes?: string | null;
}

function authHeaders(token: string): HeadersInit {
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };
}

export const moderationService = {
  async getPendingSubmissions(token: string): Promise<Submission[]> {
    const res = await fetch(`${API_BASE_URL}/api/v1/moderation/pending`, {
      headers: authHeaders(token),
    });
    if (!res.ok) throw new Error("Failed to fetch pending submissions");
    return res.json();
  },

  async reviewSubmission(
    token: string,
    payload: ReviewPayload
  ): Promise<{ id: number; submission_id: number; moderator_id: number; status: string; review_notes: string | null; reviewed_at: string }> {
    const res = await fetch(`${API_BASE_URL}/api/v1/moderation/review`, {
      method: "POST",
      headers: authHeaders(token),
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail ?? "Failed to submit review");
    }
    return res.json();
  },
};
