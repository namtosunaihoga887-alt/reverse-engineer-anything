# Modes and budgets

Budgets keep work predictable. A step is one tool call or one script run. The
numbers are defaults; the user can change them.

| Mode | Use when | Step budget | Depth | Output |
| --- | --- | --- | --- | --- |
| `quick` | One factual question, identification, or triage | 5 | Inventory and one targeted look | Short answer, evidence line per claim |
| `standard` | A feature, a format, a version diff, one subsystem | 15 | Inventory, trace one path, corroborate | Evidence report, questions marked |
| `deep` | Multi-feature audit, protocol catalog, full privacy review | 40 | Staged, one question at a time | Full report plus ledger |

## Rules

1. Say the mode and budget at the start in one line.
2. Checkpoint every 10 steps: update the ledger and decide whether to continue.
3. Stop when two consecutive steps add no new fact, even if budget remains.
4. At 80 percent of budget, list unanswered questions and ask whether to extend
   or report. Do not silently overrun.
5. Escalate `quick` to `standard` only when the first answer shows the question
   is larger than stated; tell the user why.
6. Summary first at every mode. Page into detail only for a named question.
7. In portable and guide mode a script run or a pasted command output counts as
   a step.

## Reporting a budget stop

State: questions answered, partly answered, unresolved; steps used; what the next
five steps would be. Use the resume block in the
[ledger](../../templates/evidence-ledger.md).
