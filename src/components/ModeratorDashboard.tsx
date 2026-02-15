import { useState, useEffect, useMemo } from "react";
import { getAudioFileUrl } from "../utils/api";
import {
  moderationService,
  type Submission,
  type SubmissionStatus,
} from "../services/moderationService";

interface ModeratorDashboardProps {
  token: string;
}

export function ModeratorDashboard({ token }: ModeratorDashboardProps) {
  const [pending, setPending] = useState<Submission[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [reviewingId, setReviewingId] = useState<number | null>(null);
  const [reviewNotesBySub, setReviewNotesBySub] = useState<Record<number, string>>({});

  useEffect(() => {
    let cancelled = false;
    moderationService
      .getPendingSubmissions(token)
      .then((data) => {
        if (!cancelled) setPending(data);
      })
      .catch((e) => {
        if (!cancelled) setError(e.message ?? "Failed to load");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [token]);

  const filtered = useMemo(() => {
    if (!search.trim()) return pending;
    const q = search.trim().toLowerCase();
    return pending.filter(
      (s) =>
        s.dagbani_text.toLowerCase().includes(q) ||
        (s.english_translation ?? "").toLowerCase().includes(q)
    );
  }, [pending, search]);

  const handleReview = async (submissionId: number, status: SubmissionStatus) => {
    setReviewingId(submissionId);
    setError(null);
    const review_notes = reviewNotesBySub[submissionId]?.trim() || null;
    try {
      await moderationService.reviewSubmission(token, {
        submission_id: submissionId,
        status,
        review_notes,
      });
      setPending((prev) => prev.filter((s) => s.id !== submissionId));
      setReviewNotesBySub((prev) => {
        const next = { ...prev };
        delete next[submissionId];
        return next;
      });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Review failed");
    } finally {
      setReviewingId(null);
    }
  };

  if (loading) return <p>Loading pending submissions…</p>;
  if (error) return <p role="alert">Error: {error}</p>;

  return (
    <div className="moderator-dashboard">
      <h2>Pending submissions</h2>
      <input
        type="search"
        placeholder="Search Dagbani text or English translation…"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        style={{ width: "100%", maxWidth: 400, padding: 8, marginBottom: 16 }}
      />
      <ul style={{ listStyle: "none", padding: 0 }}>
        {filtered.map((submission) => {
          const audioUrl = getAudioFileUrl(submission.audio_file_path);
          const isReviewing = reviewingId === submission.id;
          return (
            <li
              key={submission.id}
              style={{
                border: "1px solid #ddd",
                borderRadius: 8,
                padding: 16,
                marginBottom: 12,
              }}
            >
              <p><strong>Dagbani:</strong> {submission.dagbani_text}</p>
              {submission.english_translation && (
                <p><strong>English:</strong> {submission.english_translation}</p>
              )}
              <p><small>Submitted at: {submission.created_at}</small></p>
              {audioUrl && (
                <audio controls src={audioUrl} style={{ marginTop: 8, marginBottom: 8 }}>
                  Your browser does not support the audio element.
                </audio>
              )}
              <div style={{ marginTop: 12 }}>
                <textarea
                  placeholder="Review notes (optional)"
                  value={reviewNotesBySub[submission.id] ?? ""}
                  onChange={(e) =>
                    setReviewNotesBySub((prev) => ({
                      ...prev,
                      [submission.id]: e.target.value,
                    }))
                  }
                  rows={2}
                  style={{ width: "100%", maxWidth: 400, marginBottom: 8 }}
                />
                <div style={{ display: "flex", gap: 8 }}>
                  <button
                    type="button"
                    disabled={isReviewing}
                    onClick={() => handleReview(submission.id, "approved")}
                  >
                    {isReviewing ? "…" : "Approve"}
                  </button>
                  <button
                    type="button"
                    disabled={isReviewing}
                    onClick={() => handleReview(submission.id, "rejected")}
                  >
                    {isReviewing ? "…" : "Reject"}
                  </button>
                </div>
              </div>
            </li>
          );
        })}
      </ul>
      {filtered.length === 0 && (
        <p>{search ? "No matching pending submissions." : "No pending submissions."}</p>
      )}
    </div>
  );
}
