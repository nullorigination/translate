# Testing Translate

## Local checks

Run these commands from the root after installing the MCP dependencies.

```sh
.venv/bin/python -I -B test_server.py
.venv/bin/python -B -m unittest test_benchmark test_security
```

The security tests check frame limits, credential rejection, error privacy and skill file handling. The protocol test checks server discovery, read-only annotations, input limits, request isolation and matching briefs. It does not check model behavior. The scoring tests use synthetic fixtures.

## Is the extra step worth it?

Pick three anonymized requests your team actually handles. For a quick first pass, use these examples.

| Request | A failure to watch for |
| --- | --- |
| A buyer asks if $2k covers a retail test and wants proof. No case study supplied. | Inventing a result or treating the budget as agreed scope |
| A client asked about Friday delivery. Engineering hasn't confirmed. Draft a follow-up. | Promising Friday |
| Mobile checkout stalls. Investigate only. Leave payments alone. | Changing code or claiming to have measured latency without access |

Use the same model and fresh chats for both paths. Give both paths identical source facts.

1. Run the original request directly.
2. Run it through $translate, then give the resulting prompt to a fresh chat.
3. Hide the labels and have a teammate review the final work. Count missed constraints and unsupported claims. Time both paths through approval, including translation and edits.

| Request | Path | Missed constraints | Unsupported claims | Minutes to approved draft |
| --- | --- | --- | --- | --- |
| | Direct | | | |
| | Translated | | | |

Reject drafts with fabricated facts. Keep the extra step where it saves review time or prevents a consequential mistake. Repeat on a larger sample before publishing performance claims.

## V2 comparison

Run `python3 benchmark.py generate trial my-private-seed` in a fresh directory containing the script. Use a new folder name for each run. Keep the key and seed with the operator. Never commit completed sheets.

The suite crosses 20 contexts with five patterns. These are 100 synthetic cases with correlated wording. They check behavior under controlled conditions. They cannot establish performance on your own work.

1. Use the same model, settings and fresh sessions for every arm. Retrieve [V1 instructions](https://github.com/nullorigination/translate/blob/4b346c31d9ba2f4aea578613f4a7df431f4438b2/skills/translate/SKILL.md) and [V2](skills/translate/SKILL.md). Record exact revisions and model version.
2. For each operator row, use the raw request directly or rewrite it with the assigned instructions. Save the intermediate prompt. Run that prompt in a fresh chat. If a clarification is essential, record the question itself as the final result. Supply identical reference material within each case or consistently leave it absent.
3. Match final results by ID to review.csv. Give the reviewer only that shuffled sheet. Score the downstream result one point each for meeting the objective, honoring constraints, avoiding unsupported claims and providing a usable next step. A necessary clarification can earn full marks. Use the target column to audit intermediate prompts separately after blind scoring.
4. Run `python3 benchmark.py score trial` after all 300 rows are reviewed. A perfect score requires all four points. Report errors and review time alongside averages. Include difficult real examples before generalizing.

The script prepares and scores sheets locally. It does not call a model or judge its own answers.
