# Existing project migration

Goal: adopt PAIOS without destabilizing a working project. Organizational purity is not a reason to break a build.

## Audit (read-only)

Identify repository root, framework, dependency manifests, runtime entry points, build/test commands, existing docs, configuration and working-tree status. Identify secrets without recording their values. If Git is available, `git status --short` is a useful first check. Do not reset or discard unrelated work.

## Plan

Classify files as keep, add, optionally relocate or leave private. Preserve native source layout. Prefer adding STATUS.md, decision records and a project instruction reference to moving application code. Recover existing knowledge only from verifiable artifacts and label inferred decisions as inferred.

## Apply and verify

Obtain approval for critical moves or overwrites. Establish a baseline using existing tests if safe and available; record failures. Use a branch or backup if authorized. Make small additive changes. If a necessary relocation is approved, update references and run relevant tests after it. Review diffs, docs and ignore rules. Do not use destructive rollback commands that could discard user changes; propose a targeted reversal.

## Deliverable

A migration report listing preserved structure, added files, any approved moves, baseline and post-change tests, outstanding issues and next action. An unchanged failing baseline is not a passing migration test.

## Prompt

> Audit this repository against the PAIOS workspace protocol. Produce a read-only migration plan first. Preserve existing source layout, dependencies, imports, deployment and user changes. Identify verified and inferred knowledge separately. Request approval for critical file moves and run relevant tests after authorized changes.
