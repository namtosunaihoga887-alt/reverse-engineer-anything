# Platform notes: Claude, ChatGPT, Gemini

The skill text is the same on every platform. Only packaging and runtime
differ. These notes were verified against vendor documentation when written;
platforms change, so recheck before relying on a limit.

## Claude

- Upload the `.skill` package. Built by `build.py claude`.
- Code execution and file tools are typically available: use portable mode when
  REA is not connected.

## ChatGPT

- Skills follow the open Agent Skills format: a folder with `SKILL.md` (`name`
  and `description` required) plus optional `scripts/`, `references/`, `assets/`.
  Upload through Skills, Create, Upload from your computer. Built by
  `build.py chatgpt` (a zip).
- Uploaded skills are scanned before use. A skill can be marked Needs Review or
  Blocked. This skill discusses malware triage and contains defensive YARA
  heuristics, so a review flag is possible; the `defensive/` guide and
  `assets/yara/` can be removed from the package without affecting the rest.
- Zip hygiene matters: a community report found that archives whose files had
  restrictive permissions (600) installed but were not available in a session,
  while 644 files worked. `build.py` writes 644 permissions and LF line endings.
- Personal skills are added separately on desktop and on web or mobile; they do
  not sync automatically.

## Gemini

- The upload accepts a `SKILL.md`, a folder, or a zip with `SKILL.md` in its main
  folder. The skill upload rejected `.yar`; allowed types seen: PDF, CSV, PY,
  TXT, MD. `build.py gemini` renames `.yar` and `.json` to `.txt` and rewrites
  references. Keep the name kebab-case.
- Scripts that need internet access are not supported. This toolkit uses none.
- Reference files can be added only by uploading them with the skill. To update
  a skill, upload the entire skill again.
- Limits on file count and size for the consumer upload were not documented where
  checked. If an upload fails on count or size, report the message; the guides can
  be merged per folder as a fallback.
- Description length is capped at 1,024 characters (enforced for all targets).

## Behavior that does not depend on the platform

Evidence labels, scope gate, budgets, review and report format are identical.
Mode selection (REA, portable, guide) is decided at runtime from the tools that
are actually present.
