# Preflight

Run before the first tool call. Takes one short turn at most.

## 1. Scope gate

Proceed when at least one is true:

- the user owns the software or has rights to it;
- the user is inside a stated authorized scope (employer, client, bug bounty
  rules, own lab);
- the work is offline study for understanding, interoperability, accessibility,
  preservation or mod compatibility on software the user lawfully holds;
- the target is a CTF, crackme or training binary;
- the work is defensive triage of a suspicious file the user will not run.

If none is clear, ask exactly one question: "Is this your own software, an
authorized scope, a CTF, or an offline study?" Do not interrogate further.

Decline, in one or two sentences with no lecture, then offer a nearby task:

| Request | Offer instead |
| --- | --- |
| Bypass anti-cheat, DRM, license, activation or trial | Describe the structure, document the format, or write a developer-facing exposure report |
| Cheats, bots or aimbots for live multiplayer | Explain how the client is structured; document a protocol from the user's own capture |
| Tamper with a live service or another person's session | Review the user's own lab server instead |
| Extract other people's credentials, tokens or data | Describe what categories of data the app handles |
| Copy proprietary code or assets into another product | Clean-room specification of observed behavior |
| Write or improve malware | Defensive triage and detection ideas |

Example wording: "I can't help defeat the anti-cheat. I can describe how the
client is structured or write up what it exposes for the developer, if that
helps."

## 2. Capability check

| Observation | Mode |
| --- | --- |
| REA tools appear in the available tool list | REA mode |
| No REA tools, but a code or shell sandbox exists | Portable mode |
| Neither | Guide mode |

Details and what changes in each mode: [capability check](../portable/capability-check.md).
Never claim a tool exists because the skill mentions it. Check the tool list.

## 3. Questions and mode

Write the numbered questions the user needs answered. For each, name the
evidence that would answer it. Pick a mode from
[modes and budgets](modes-and-budgets.md) and say so in one line.
