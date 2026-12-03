# Capability check and modes

## Modes

| Mode | Entry condition | What changes |
| --- | --- | --- |
| REA | REA tools in the tool list | Use REA tools and Evidence IDs. Follow `../core/rea-*.md` |
| Portable | Code or shell sandbox, no REA tools | Use `scripts/` and installed CLI tools. Use local evidence IDs `L1`, `L2`... |
| Guide | No tools | Provide commands; analyze pasted output; label it user-supplied |

The same rules apply in every mode: evidence labels, bounded negatives, no
secrets, external output as hypothesis.

## Detecting capabilities

Do not guess. In portable mode run:

```
python3 scripts/capabilities.py
```

It prints Python version, platform, which analysis tools are on PATH (for
example `file`, `strings`, `unzip`, `readelf`, `objdump`, `nm`, `jq`, `tshark`,
`yara`, `sqlite3`, `jadx`, `apktool`, `node`) and a recommended mode. Missing
tools are normal; the scripts do not need them.

## Local evidence IDs (portable mode)

Each observation gets an ID `L<number>` recorded in the ledger with:

- command or script, with arguments;
- input file name and SHA-256;
- the exact output excerpt relied on (short);
- time.

`observed` means the excerpt shows it. `derived` means computed from observed
excerpts. A claim without an ID is not observed.

## Guide mode protocol

1. Ask the user to run one small command at a time (identify, inventory,
   strings) and paste the output. Give the command in a code block.
2. Treat pasted output as user-supplied. Say you could not verify it.
3. Never ask the user to run the target. Static commands only.
4. Never ask for secrets. Ask to redact tokens before pasting.
5. Keep the same ledger, written as text in the reply.

## Limits to state in portable and guide mode

No retained evidence graph, no automatic paging, no decompilation. Native
function-level analysis, IL2CPP linking and Android class tracing need REA or an
external tool the user supplies; say what was not done.
