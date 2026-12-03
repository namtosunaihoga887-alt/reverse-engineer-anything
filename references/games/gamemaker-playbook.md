# GameMaker playbook

Scope rules: [00-scope-and-questions.md](00-scope-and-questions.md).

## 1. Identify

- Windows builds usually ship `data.win`; Android builds `game.droid`; others
  `game.ios` or `game.unx`. The file is an IFF container beginning with `FORM`.
- `python3 scripts/identify_bundle.py data.win` lists the chunk names and sizes
  (for example `GEN8`, `STRG`, `CODE`, `TXTR`, `AUDO`). `GEN8` holds general
  project information such as the game name and bytecode version.
- Compiled to native (YYC) builds carry the logic in the executable instead of
  bytecode: use the native route.

## 2. Inventory

Record chunk list, sizes, and the external files next to `data.win`
(`*.ogg` or `*.dat` audio, `options.ini`, language files). A very large `AUDO` or
`TXTR` chunk is normal; the logic is in `CODE` plus `STRG`.

## 3. What can be read

- `STRG`: string table. Run `strings_scan.py` on `data.win` to see URLs, paths and
  messages. This is the main cheap source of declared endpoints and save paths.
- `CODE`/`GEN8`: bytecode and metadata. This skill does not decompile GameMaker
  bytecode. Report chunk sizes and the declared bytecode version, mark logic as
  unknown, and say that a dedicated GameMaker data viewer would be needed.
- Save files: usually `.sav`/`.dat` or `ini` files in the save directory; use
  [save-files.md](save-files.md).

## 4. Typical goals

- Localization and text extraction on a game the user owns (read `STRG`).
- Documenting the save format with several saves that differ by one action.
- Checking declared network use before an update.

## Output

Chunk table, declared metadata, string-derived indicators (hosts, paths, with
secrets masked), and a not-decoded list (`CODE`, textures, audio).
