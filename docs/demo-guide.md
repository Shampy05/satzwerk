# Satzwerk demo guide

The demo is served at `/ai/demo` by the FastAPI app. It is a small writing studio for German and French. Choose a language and a CEFR writing level, write a short draft, then select **Check Writing**. The level is sent with each analysis request so the feedback matches the learner's level. **New Topic** requests a writing scenario at the selected level.

## Access

Analysis, topic generation and the ledger all require a logged-in account. The page itself loads without one, but every **Check Writing**, **New Topic** and **Sync** request returns `401` until you paste a valid access token.

1. Register with `POST /auth/register` using `username`, `email` and `password` (name fields are optional). The verification code is emailed to that address. Locally, open Mailpit at http://localhost:8025 to read it.
2. Verify the account with `POST /auth/verify-code`, passing the email or username as `identifier` and the six-digit `code`.
3. Log in with `POST /auth/login`, passing `identifier` and `password`. The response includes an `access_token` and a `refresh_token`.
4. Open **Ledger** in the demo and paste the `access_token` into the token field. The field also accepts the full `Bearer <access_token>` form.

The demo has no sign-up or login form, so use the API for these steps (or its interactive docs at `/docs`). Paste the access token, not the refresh token. Access tokens expire after 30 minutes by default; log in again to get a new one when the demo reports an invalid token.

The demo's token field still says "Guest mode" and "optional". That text is out of date: guest access was removed.

## Writing and feedback

- The editor accepts a sentence or a short paragraph. It doesn't correct text while the learner types.
- Wrap uncertain words in question marks to ask the evaluator to check that phrase, for example `Ich gehe ?zu den? Bahnhof.` If the phrase is correct, it appears as a confirmation. If it is wrong, it gets a feedback card.
- Feedback first locates the sentence and quotes the exact text. The learner can then reveal the grammar category (L3), an explanation of the rule (L4) and finally a correction (L5), one step at a time.
- After feedback, edit the draft and select **Check Revision**. Repeat until the draft has no remaining cards. **Start over** begins a fresh attempt.
- **Try** buttons load sample drafts, including a clean example and examples with uncertain phrases. `Cmd/Ctrl+Enter` submits the current draft.

## Personal Error Ledger

Each first submission records the diagnosed pattern counts in the user's error ledger. When a revision no longer contains a pattern that was flagged before, that pattern's count goes down. Revisions never add counts. Select **Sync** to load the account's top weakness patterns for the selected language.

The ledger is kept separately for each language. It ranks treatable patterns and gives extra weight to those at or below the learner's level. **New Topic** uses those patterns to build a scenario that requires them.

## Run locally

Start the app as described in the [README](../README.md), then visit http://localhost:8000/ai/demo. Live analysis and topic generation need the database, Valkey and model credentials to be available.
