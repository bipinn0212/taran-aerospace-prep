# Duplicate reasoning detection

Apply to every candidate against all approved, pending and rejected records; rejected items can still reveal reused reasoning.

1. Exact: compare SHA-256 of normalised question text, four options and mathematical notation; ignore harmless whitespace and option order only for duplicate analysis. Exact match blocks approval.
2. Mathematical equivalence: canonicalise expressions where safe (algebraic simplification, variable renaming, units and answer-option permutations). A change only to constants, symbols, context story or option ordering is a duplicate if the same method solves it unchanged. Block approval.
3. Mechanism signature: compare `(subject, topic, reasoning mechanism, key insight, interacting constraints, misconception pattern, solution structure)`. Same decisive insight and same constraint interactions form one reasoning cluster even with different wording. Flag for independent review and avoid more than one item from the cluster in a single exam.
4. Semantic review: a shared topic alone is not a duplicate. Different indispensable insights or materially different constraint structures may justify separate questions. Human reviewer records `duplicate`, `near_duplicate`, or `distinct`, matching IDs and rationale. Unresolved near duplicates cannot enter approved bank.
5. Record the comparison algorithm/version, matched IDs, canonicalisation limits and review outcome. Do not rely on a similarity percentage alone. If symbolic comparison is uncertain, escalate; never auto-approve.
