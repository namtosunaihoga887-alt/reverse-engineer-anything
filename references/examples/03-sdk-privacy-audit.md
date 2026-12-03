# Example 3: SDK and data-flow review of the user's own Android game (portable mode)

> Synthetic example. It shows format and discipline. Names, digests, counts and tool output are invented for illustration; they are not results from a real target or tool run.

## Request

"We own a casual game and need an SDK and data-flow map for our privacy review. I'm giving you the release APK and a HAR from my own device."

## Preflight

Scope: own app, privacy review (technical input, not legal advice). Mode: deep (40 steps), checkpoint every 10.

## Plan card

1. Which third-party SDKs ship?
2. Which hosts does the app contact before and after consent?
3. Which data categories can be observed or are only declared?

## Steps (summary)

1. `python3 scripts/inventory.py game.apk`, then extract class names with the user's tooling into names.txt (L1).
2. `python3 scripts/sdk_match.py names.txt` (L2).
3. `python3 scripts/har_summary.py pre_consent.har` and `post_consent.har` (L3, L4).
4. Compare host lists and cookie or header names between the two captures.

## Scope

The user's own app and own device captures, privacy review of the shipped build. Static inventory and passive captures only.

## Questions

| # | Question | Status | Findings |
| --- | --- | --- | --- |
| 1 | Which third-party SDKs ship? | answered | F1 |
| 2 | Is traffic to analytics hosts present before consent? | answered | F2 |
| 3 | Which data categories are collected? | partial | F3 |

## Findings

### F1: Four SDK signatures match
- **Claim**: Class names match signatures for an attribution SDK, an analytics SDK, an ad SDK and a crash-reporting SDK.
- **Evidence type**: observed
- **Evidence**: L2 (sdk_match.py output for names.txt, 4 matches)
- **Boundary**: Class names from the release APK's DEX files only.
- **Confidence**: medium
- **Unknowns**: Whether each SDK is initialized and what it collects.

### F2: Two analytics hosts contacted before the consent dialog was accepted
- **Claim**: In the pre-consent capture the app sent requests to an analytics host and a crash-reporting host; the ad host appears only after consent.
- **Evidence type**: observed
- **Evidence**: L3, L4 (host tables from the two captures)
- **Boundary**: One fresh install on one device, about 3 minutes before the consent choice.
- **Confidence**: medium
- **Unknowns**: Payload contents; whether the traffic is configured as consent-exempt.

### F3: Data categories are only partly visible
- **Claim**: Request shapes show query parameter names consistent with a device identifier and an event name; no location parameter names were seen.
- **Evidence type**: inferred
- **Evidence**: L3, L4 (query key names in the endpoint tables; values are redacted by the script)
- **Boundary**: Query key names only; bodies and headers were not read.
- **Confidence**: low
- **Unknowns**: Body contents and any encrypted payloads.

## Limitations

Class-name matches do not show behavior. One device, one session per consent state. Encrypted bodies were not examined. Regulatory conclusions belong to the user's counsel; this report is technical input only.

## Questions for the developer

Is the pre-consent analytics traffic intended, and does the consent dialog describe it?
