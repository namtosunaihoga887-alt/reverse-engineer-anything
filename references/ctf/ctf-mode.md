# CTF and crackme mode

For challenges built for practice: CTF reversing tasks, crackmes, wargames and
training binaries. The task is to understand the validation or hidden logic
and recover the intended answer.

## Gate

Confirm the target is a CTF, crackme or training binary (event name, platform,
author's challenge page, or the user's statement). If it is a real product's
license, activation, DRM or anti-cheat check, stop and use the normal scope
rules in `SKILL.md`: no keygens or bypasses for real software.

## Fast path

1. **Triage** (minutes): `open_binary`, `binary_overview` where available, or `python3 scripts/binary_summary.py` in portable mode;
   `inspect_binary_hardening`, `inspect_native_exports`, `inspect_pe_imports`
   or `inspect_elf_dependencies`; language markers via `inspect_go_binary`,
   `inspect_rust_binary`, `inspect_managed_artifact`, `inspect_python_pyc`.
2. **Strings and entry**: find the prompt/success/failure strings and follow
   cross-references to the routine that decides between them.
3. **Read the check**: `analyze_function` on that routine and its callees.
   Classify it: direct comparison, per-byte transform plus compare, hash or
   checksum, table lookup, VM/bytecode interpreter, arithmetic constraints.
4. **Model it**: write the transform in a short script. For arithmetic or bit
   constraints, express them as equations and solve with a constraint solver
   (for example z3 in Python) instead of hand-solving.
5. **Verify** on the challenge's own checker or a local run in a sandbox. For
   remote challenges, follow the event's rules on automation and rate limits.
6. **Write up** with [../../templates/ctf-writeup.md](../../templates/ctf-writeup.md).

## Patterns worth recognizing

| Pattern | Signs | Approach |
| --- | --- | --- |
| Static compare | Flag string or XOR-ed constant in data | Decode the constant offline |
| Per-byte transform | Loop over input with fixed-size table or key | Invert the transform |
| Constraint chain | Many small comparisons between input bytes | Solver |
| Custom VM | Dispatch loop on opcode bytes | Write a disassembler for the VM, then read the program |
| Anti-debug or packing | Early checks, self-modifying code | Static unpacking path; document, then continue |
| Managed or script targets | .NET, Python, Java, JS | Decompile and read; same logic classes |

## Limits and honesty

- Say which parts were read, which were assumed, and whether the answer was
  verified.
- Decompiler output is a hypothesis; confirm the key transform against the
  disassembly or a controlled run.
- Do not run unknown binaries outside an isolated environment.

## Output

Triage notes, the class of check, the model or solver script, the recovered answer with how it was verified (and by whom), and limits.

Report with [the evidence report format](../../templates/evidence-report.md): each finding has a type (observed, derived, inferred, unknown), evidence, boundary, confidence and unknowns, and every question is marked answered, partial or unresolved.
