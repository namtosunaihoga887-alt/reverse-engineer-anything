# React Native and Hermes

REA analyzes plain JavaScript bundles. It does not decode Hermes bytecode (HBC).
This guide covers identification with REA and optional external tooling that the
user supplies.

## Identify

1. `inspect_android_package` and `inspect_artifact` to find
   `assets/index.android.bundle` (Android) or `main.jsbundle` in the iOS bundle.
2. Decide the format:
   - plain JavaScript text: `analyze_javascript_application` applies;
   - Hermes bytecode: check the magic with `scripts/identify_bundle.py`
     (reports "Hermes bytecode, version N" or "not Hermes").
3. Record the Hermes bytecode version. Tool support depends on it.

## Hermes bytecode: external tools (caller-supplied, optional)

These are not part of REA. Treat their output as external tool output, not REA
Evidence: record the tool name, version, command and input digest.

- `hermes-dec` (P1 Security): disassembles to HASM and produces pseudo-code
  that is not valid JavaScript (control structures are not fully rebuilt).
  Aims at wide version coverage. Its README states the intent is compatibility
  with public Hermes bytecode versions; verify the version you hold.
- `hbctool`: disassembles and assembles. Its README lists a limited set of
  bytecode versions (59, 62, 74, 76 at last check). This guide covers only the
  disassembly use; patching and re-assembling third-party apps is out of scope.
- `hbcdump` from the Hermes source tree supports the exact Hermes version it was
  built from.

Check current versions and support yourself; this list was true when written and
tool support changes.

## Workflow with external output

1. Run the tool on a copy of the bundle, outside the target.
2. Import findings as hypotheses: strings, function names, API endpoints.
3. Cross-check against REA evidence: manifest declarations, other bundles,
   observed traffic.
4. Report which claims rest on pseudo-code from an external tool and mark them
   inferred.

## Limits to state

- Pseudo-code is a hypothesis. Control flow can be wrong or missing.
- Minified or obfuscated names are observed names.
- Hermes bytecode in a release build usually has no source map; JavaScript
  source recovery is not claimed.
- Native modules (`.so`) carry logic too: analyze them separately.

## Output

Bundle format and Hermes version, declared hosts and strings, any external-tool output labeled as such, and unknown bytecode behavior.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
