# Desktop apps

| Target | First move |
| --- | --- |
| Electron | `analyze_javascript_application` on the ASAR or tree; `inspect_electron_fuses` before any main-process Inspector attempt; `audit_release_exposure` |
| Native Windows | `inspect_pe_imports`, `inspect_pe_resources`, `inspect_pe_certificates`, `inspect_binary_hardening`, then `open_binary` |
| Managed .NET | `inspect_managed_artifact`; NativeAOT follows the native route |
| Go / Rust | `inspect_go_binary` / `inspect_rust_binary` |
| Python-packaged | PyInstaller via `open_binary` plus `inspect_artifact`; `inspect_python_pyc` for bytecode |
| Installers and packages | `.msix`/`.appx`, `.deb`, `.pkg`, `.dmg`, `.nupkg`, `.vsix`: inventory scripts and declared install actions before code |
| Local data | `inspect_sqlite_database` on a quiescent snapshot |
| Linux app environment from a task | `../core/desktop-build.md` |

## Rules

- Inventory before code. A packaged app's real logic often sits in a layer other
  than the carrier executable.
- Signatures are identity observations. They are not verified trust.
- Report hardening and exposure as declarations (`inspect_binary_hardening`,
  `audit_release_exposure`); unknown and unassessed checks stay in the report.
- Do not run the target unless the request declares it; use the runtime guide
  `../core/runtime-observation.md` for declared launch or attach.

## Output

Identity and packaging facts, hardening and exposure declarations, SDK or dependency inventory, and unknown layers.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
