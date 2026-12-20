---
name: check
description: Check a project before a release or submission - tests, lint, npm audit, unsaved work, develop vs main vs production, committed secrets, README and dead links - as one pass/fail list. Use when the user types /check, or asks whether a project is ready, up to date or safe to release.
argument-hint: "[folder or repo name]"
allowed-tools: Bash(start-check:*)
---

!`start-check "$ARGUMENTS" || true`

Show the list above to the user exactly as is, in a code block. Then, only if something failed (✗) or needs a look (!), add one short line for each saying how to fix it, and offer to fix the ones you can. Don't run the checks again, and don't change, commit or deploy anything until the user says so.
