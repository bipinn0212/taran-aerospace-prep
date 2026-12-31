# Validated question bank: mandatory workflow

## Separation and storage
Question generation and final examination assembly are separate operations. Store mutable bank records in a durable, version-controlled repository or explicitly supplied persistent store, **not inside the installed skill archive**. Do not claim persistence without writing to that store. The suggested repository tree is documented in `question-bank-data-specification.md`. Never change `ingestion/incoming/`, `ingestion/feedback/`, the canonical examination JSON schema or learning-feedback schema.

## State machine
1. Generate an original candidate with immutable UUIDv4 `question_id` and version 1, using `reasoning-first-generation.md`. Store the complete private record in `question-bank/candidates/`, never an active-exam public location.
2. Validate content and independent solutions. Submit the candidate ID, version, content hash and evidence to an independent quality reviewer. Accept only a structured review linked to that exact hash and version; do not treat generator self-review as independent approval.
3. On a passing review of correctness, originality, syllabus, four-option uniqueness, feedback completeness, actual difficulty >=4, and duplicate detection, create an immutable approved snapshot under `question-bank/approved/`. Retain the review event and provenance. On failure, move the candidate to `question-bank/rejected/` or retain as rejected outside approved; do not silently relabel it.
4. Revising a candidate increments its version and invalidates prior approval for the revised version. Never overwrite an approved snapshot. Keep accepted questions unchanged when revising rejected or pending candidates. A changed approved item is a new candidate version requiring a new independent review.
5. Assembly must read only approved snapshots with matching content hash, passing current review and no active withdrawal. Enforce subject, syllabus, topic coverage, level, no duplicate reasoning cluster, requested count, and timing. If insufficient approved items exist, stop and report shortfall. Never generate unapproved filler during assembly.
6. Export only existing supported canonical examination keys and the existing learning-feedback sidecar fields. Maintain a private assembly manifest mapping exam position to question ID/version/hash and reviewer ID. Never embed bank metadata in canonical examination JSON unless the deployed schema explicitly supports it. Preserve delayed feedback and conceal answers during active attempts.

## Duplicate detection
Follow `duplicate-detection-rules.md`. Run exact text and canonical maths checks first, then mechanism-signature comparison and human review of suspected semantic duplicates. Block exact or materially equivalent reasoning duplicates; flag similar topic alone as insufficient. Record decisions and reviewer.

## Security and lifecycle
Bank records contain answer keys and must be access-controlled. Keep student-facing exam payload separate from private solutions until submission/release. Track append-only review events, timestamps, reviewer identity, evidence, calibration references, reason codes and source content hashes. Support withdrawal without deleting historical approval records or changing prior exam attempts. Do not migrate historical examinations.
