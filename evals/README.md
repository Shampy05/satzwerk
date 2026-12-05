# Offline evals

The golden set gates changes to the Analyzer: prompts, models, reasoning effort and the evaluator loop. Unit tests can't do this, because they fake the model.

```sh
uv run python -m evals.run                         # every Case, 3 runs each
uv run python -m evals.run --runs 1 --case regression
OPENAI_LLM_MODEL=openai/gpt-6-luna CRITIC_LLM_MODEL=openai/gpt-6-luna uv run python -m evals.run
```

The runner calls the LangGraph loop directly, so nothing is cached or recorded and Postgres isn't needed. With LangSmith tracing on in `.env`, runs go to the `satzwerk-evals` project, tagged with the Case id. Results are saved to `evals/results/<time>-v<ANALYZER_VERSION>.json`. Commit the run you compare against.

## A Case

One JSON object per line in `golden.jsonl`:

| Field | Meaning |
| :--- | :--- |
| `id` | Unique, e.g. `fr-007` or `fr-reg-chez-moi` |
| `language`, `cefr` | As the Draft was submitted |
| `text` | The Draft, copied exactly (L16) |
| `source` | Where it came from: a learner and date, a commit, a corpus |
| `tags` | Free-form. `--case` selects by id or tag |
| `exhaustive` | `true` when every Error is labelled. Then a Card that matches no label counts as false. Otherwise it is only listed as unlabelled |
| `expected` | Real Errors: `quote`, `pattern_code`, `tier` (`certain`, `unsure` or `out-of-scope`, L17), and `ref` (the grammar section, required for `certain`) |
| `forbidden` | False Cards you never want again: `quote`, `pattern_codes` (`null` means any code) and `reason` |

Loading fails if a quote isn't verbatim in the text, a code belongs to the other language, or a `certain` label has no `ref`.

## How Cards are scored

A Card matches a label the same way the server matches the same Error across Submissions (`same_error`): the same code, and one quote containing the other. A forbidden span uses the same containment, so keep its quote as tight as the false Card was.

| Outcome | When |
| :--- | :--- |
| `forbidden` | It overlaps a forbidden span (with a listed code). This is the hard gate and also counts against precision |
| `correct` | It matches a `certain` label |
| `wrong_code` | It overlaps a `certain` label but has another code |
| `ignored` | It overlaps an `unsure` or `out-of-scope` label |
| `false` | It matches nothing, in an `exhaustive` Case |
| `unlabelled` | It matches nothing, in a Case that isn't exhaustive. It's listed for you to label and left out of precision |

- **Precision** = correct ÷ (correct + wrong code + false + forbidden), pooled over every run.
- **Recall** = `certain` labels found ÷ `certain` labels, pooled over every run. A failed run finds none.

Known looseness: a Card quoting a whole clause matches every same-code label inside it.

## Turning unlabelled Cards into labels

The report's "To review" list shows every unlabelled Card. For each one, either add it to `expected` (a real Error) or to `forbidden` (a false Card). Once nothing is unlabelled, the Case is effectively scored. Labelling the model's output this way is quick, but it anchors you to what the model found and never measures recall. Label a few Cases exhaustively before you look at any output.
