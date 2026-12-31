# Question-bank data specification

Persistent repository layout (proposed, separate from existing ingestion paths):

```text
question-bank/
  candidates/<question_id>/v<version>.json
  approved/<question_id>/v<version>.json
  rejected/<question_id>/v<version>.json
  reviews/<question_id>/events.jsonl
  manifests/<exam_id>.json
  indexes/mechanism-index.json
```

Every private candidate JSON must contain: `question_id` (UUIDv4), `version` (positive integer), `content_sha256`, `subject` (Maths or Physics), `topic`, `syllabus_reference`, `question_text`, `options` (exactly A,B,C,D), `correct_answer` (one of A-D), `worked_solution`, `learning_feedback` (worked steps, distractor explanations, common mistakes, takeaway), `difficulty_assessment` (`intended_level`, `assessed_level`, `reasoning_mechanism`, `key_insight`, `constraints`, `justification`, `confidence`), `review_status` (candidate, pending_review, approved, rejected, withdrawn), `calibration_references` (IDs, confidence, provisional status), `reasoning_signature` (topic, mechanism, insight, constraint pattern, misconception pattern), `created_at`, `updated_at`, `review_history` (append-only event references).

Review event fields: `review_id`, `question_id`, `version`, `content_sha256`, `reviewer_id`, `reviewer_independent` (true required for approval), `reviewed_at`, `decision`, `actual_difficulty`, `correctness_pass`, `answer_uniqueness_pass`, `originality_pass`, `syllabus_pass`, `feedback_pass`, `duplicate_check`, `evidence`, `notes`. An approval is invalid if its hash differs from the current candidate snapshot. Keep history immutable.

Assembly manifest: `exam_id`, `created_at`, `selection_criteria`, `selected` array of (`position`, `question_id`, `version`, `content_sha256`, `review_id`), `validation_status`. It is private and never uploaded to exam ingestion.

Candidate records are NOT canonical examination JSON. Map only schema-supported question fields to `examination.json`; map supported learning feedback to `question-feedback.json`. Verify the deployed schema before export. Never add these bank fields to canonical outputs by assumption.
