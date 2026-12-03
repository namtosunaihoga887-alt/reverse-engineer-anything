# Privacy and SDK data-flow audit mode

Goal: a data-flow map for an app or game the user owns or is authorized to
review: which SDKs are shipped, which data categories the app can reach, and
which destinations were observed. It supports privacy notices and compliance
work (for example GDPR, India's DPDP Act, CCPA). It is not legal advice.

## Evidence sources

| Question | Source | Tool |
| --- | --- | --- |
| Which SDKs ship? | Package and class names, declared services/receivers, native libs | `inspect_android_package`, `search_android_classes`, `scripts/sdk_match.py`, `inspect_artifact` |
| What data can the app reach? | Permissions, entitlements, privacy manifest, declared APIs | `inspect_android_package`, `open_bundle_resources` |
| What does the app say it collects? | Store data-safety / privacy label, privacy policy | user-supplied documents |
| Where does data go? | Captured traffic from the user's own device/account | `inspect_web_network_capture`, `inspect_pcap_capture` |
| Is collection gated by consent? | Consent flow in code and behavior before/after consent | code trace; runtime capture before and after consent |
| What is stored locally? | App data directory of the user's own build | `inspect_sqlite_database` on a snapshot |

## Workflow

1. **Scope**: app, version, platform, regions of interest, and the questions the
   review must answer. Own app or authorized review only.
2. **SDK inventory**: extract class and package names, run
   `python3 scripts/sdk_match.py names.txt`, then confirm each hit with a
   manifest entry or code reference. Add SDKs the signature list does not know.
3. **Permission map**: list each permission/entitlement, the feature it
   supports (if traced) and whether it is used by first-party code or only by an
   SDK.
4. **Traffic map**: from the user's own session captures, list destination
   hosts, endpoints, timing (before or after consent, at launch, in background)
   and payload shape categories. Group hosts by the SDK or party they belong to
   only when evidence supports the link.
5. **Consent behavior**: capture a fresh install before consent, after consent,
   and after withdrawal. Report what traffic changes. A single run covers the
   exercised paths only.
6. **Data categories**: map observed or declared fields to categories (device
   identifiers, advertising id, approximate location, usage events, purchase
   data, crash data, contact or account data). Label each observed, declared,
   inferred or unknown.
7. **Gaps against disclosures**: compare the map to the privacy policy and the
   store declarations the user supplied. Report differences as questions for the
   developer or counsel, not as violations.
8. **Write up** with [../../templates/sdk-data-flow-map.md](../../templates/sdk-data-flow-map.md).

## Rules

- Name match is not behavior. An SDK class existing does not show it is
  initialized, enabled or receiving data.
- Encrypted payloads stay opaque. Say what is unknown instead of guessing
  contents from destination alone.
- Redact identifiers and tokens found in captures; report their categories.
- Do not accuse; describe what was observed with its limits.
- Regulatory conclusions belong to the user's counsel. Say which regime the user
  asked about and that the mapping is technical input only.

## Output

The [SDK and data-flow map](../../templates/sdk-data-flow-map.md), consent-state comparison, questions for the developer or counsel, and unknowns.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
