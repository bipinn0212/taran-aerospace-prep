# Compatibility report

- Baseline: previously packaged reasoning-first skill, retained intact except SKILL.md addition and three new references.
- Unchanged: examination and learning-feedback schemas, existing scripts, GitHub ingestion paths, MathJax, worked solutions, delayed feedback, interactive quizzes, progress tracking, targeted retests.
- No historical examination migration. No candidate data migrated or approved.
- Structural checks: skill package validation, JSON references parse, Python scripts syntax; existing files compared byte-for-byte.
- Not verified: live repository persistence, independent reviewer connector, deployed schema, end-to-end ingestion, bank concurrency and exam delivery. Approval is therefore a specified gate, not a claim of a running backend.
- Risk: the existing skill historically allows direct exam generation. New bank gate explicitly supersedes direct assembly for future exams. An empty bank must cause a shortfall, not fallback generation.
