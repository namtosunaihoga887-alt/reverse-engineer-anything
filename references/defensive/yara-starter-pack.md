# Defensive YARA starter pack

Purpose: triage aid for suspicious game-related files such as fake cheat
loaders, trojaned mods and dropper scripts. Rules live in
`assets/yara/game-and-loader-heuristics.yar`.

## Scope

Defensive analysis only: inventory and flag, then report. Do not execute the
sample, do not modify it to evade the rules, and do not write or improve the
malware itself.

## Use

1. Inventory the sample first (`open_binary`, `inspect_artifact`, the PE tools
   `inspect_pe_imports`, `inspect_pe_certificates`, `inspect_pe_resources`).
2. For packed Python (PyInstaller), list the archive members and run rules on
   the extracted script/pyc members as well as the carrier. Compressed members
   hide strings from the carrier-level scan.
3. Run `inspect_yara_matches` with the target file and `rule_paths` pointing to
   the rule file, or the `yara` command on your own machine.
4. Read results as a score: each rule requires several independent indicators.
   A match raises priority; it does not prove malice. A miss does not clear a
   file.
5. Record rule name, version, matched strings and the file digest in the report.

## Validate and tune

- `python3 scripts/lint_yara.py assets/yara/*.yar` checks structure only. It is
  not the YARA compiler; compile with `yara`/`yarac` before use.
- Test every rule on a clean corpus of legitimate software (browser tools,
  backup tools, admin scripts, popular mods). Loosen or tighten indicator counts
  and record the false-positive findings in the rule's `meta`.
- Add rules from your own samples with the same meta fields (`description`,
  `confidence`, `severity`, `false_positives`, `version`).

## What the starter rules cover

| Rule | Looks for | Typical false positives |
| --- | --- | --- |
| `HEUR_Browser_Credential_Store_Plus_Exfil_Channel` | Several browser profile/credential store paths plus a webhook or bot-API channel | Browser data tools, backup utilities |
| `HEUR_Messaging_App_Token_Store_Plus_Exfil_Channel` | Chat-client local storage paths plus an exfiltration channel | Chat plugins, backup tools |
| `HEUR_Defender_Exclusion_Plus_Download_Cradle_Script` | Antivirus exclusion/disable plus download and launch in a small script | Admin and deployment scripts |
| `INFO_PyInstaller_Carrier_Executable` | PyInstaller carrier (informational routing, not detection) | Most PyInstaller apps |

## Reporting

Findings: indicator, location (member and offset where available), rule,
confidence, what it suggests, what would confirm it, and unknowns. Recommend
containment steps (do not run, preserve the sample hash, rotate credentials if
a user already ran it) without claiming a family or attribution the evidence
does not support.
