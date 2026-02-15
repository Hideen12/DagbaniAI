import { getAudioFileUrl } from "../utils/api";

export interface SubmissionItem {
  id: number;
  submitter_id: number;
  dagbani_text: string;
  english_translation?: string | null;
  pronunciation_notes?: string | null;
  grammar_notes?: string | null;
  audio_file_path?: string | null;
  status: string;
  created_at: string;
  updated_at?: string | null;
}

interface SubmissionHistoryProps {
  submissions: SubmissionItem[];
}

export function SubmissionHistory({ submissions }: SubmissionHistoryProps) {
  return (
    <div className="submission-history">
      {submissions.length === 0 ? (
        <p>No submissions yet.</p>
      ) : (
        <ul style={{ listStyle: "none", padding: 0 }}>
          {submissions.map((submission) => {
            const audioUrl = getAudioFileUrl(submission.audio_file_path);
            return (
              <li
                key={submission.id}
                style={{
                  border: "1px solid #eee",
                  borderRadius: 8,
                  padding: 16,
                  marginBottom: 12,
                }}
              >
                <p><strong>Dagbani:</strong> {submission.dagbani_text}</p>
                {submission.english_translation && (
                  <p><strong>English:</strong> {submission.english_translation}</p>
                )}
                <p><small>Status: {submission.status}</small></p>
                {audioUrl && (
                  <audio controls src={audioUrl} style={{ marginTop: 8 }}>
                    Your browser does not support the audio element.
                  </audio>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
