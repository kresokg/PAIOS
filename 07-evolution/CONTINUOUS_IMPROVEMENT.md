# Continuous improvement

Improve PAIOS from real usage, not from speculative additions. A methodology must earn the complexity it introduces.

## Review cycle

After a milestone or weekly during active use, compare the intended outcome with actual work. Ask: what helped, what was ignored, what repeated, what failed, what was lost between sessions? Record concrete examples from traces and project status.

## Metrics

Track milestone completion, time to verified first result, number of meaningful assets reused, handoff success, documentation maintenance time, defects or rework, and commercial validation outcomes where relevant. Establish a baseline before claiming improvements. Avoid rewarding file counts or agent counts as proxies for useful work.

## Change process

Write a proposed change, rationale, evidence, affected documents and success criterion. Test on a small task. Keep only changes that improve outcomes or reduce risk. Version the system and update CHANGELOG.md; preserve previous versions through Git or a backup. Changes to global agent instructions require deliberate user approval. Do not let agents silently rewrite their own authority or safety boundaries.

## Removal principle

If a folder, role or template repeatedly adds maintenance without benefit, simplify or remove it from the standard template after review. Project-specific exceptions are allowed and should not automatically become global rules.
