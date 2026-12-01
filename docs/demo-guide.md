# Satzwerk demo guide

The demo is served at `/ai/demo` by the FastAPI app. It is a small writing studio for German and French. Choose a language and a CEFR writing level, write a short draft, then select **Check Writing**. The level is sent with each analysis request so the feedback matches the learner's level. **New Topic** requests a writing scenario at the selected level.

## Access

Satzwerk is invite-only. The page opens on a sign-in screen, and everything else needs an account.

1. **Get an invite.** An admin calls `POST /auth/invites` with the learner's email. Before any admin exists, someone at a trusted shell runs `uv run python -m src.auth.cli create-invite <email>` instead. Both give a sign-up link like `/ai/demo?invite=<token>`, shown once. Send it to the learner. It works for one account, for that email address only, until it expires (7 days by default).
2. **Create the account.** The link opens the page on **Create your account**. The token leaves the address bar as soon as the page loads, and the tab remembers it until the account exists. Use the email address the invite was sent to.
3. **Verify.** A 6-digit code is emailed to that address. Locally, read it in Mailpit at http://localhost:8025. Entering it signs the learner straight in. **Send a new code** works once a minute.
4. **Write.** The learner stays signed in across reloads. The page renews the 30-minute access token by itself, and asks for the password again only once the 7-day refresh token runs out. If that happens mid-Draft, signing back in as the same learner keeps the Draft on screen.

**Forgot password?** on the sign-in screen emails a reset link. It opens the reset page at `/auth/reset-password`.

The account button (top right) shows who is signed in, their Error Ledger, and **Log out**. Logging out clears the Draft, the Writing Task on screen and the Weaknesses, so the next learner on the same device starts clean.

Tokens are kept in the browser's `localStorage`, so any script running on this page could read them. The page loads nothing from another origin (its CSS is compiled and its fonts are self-hosted), its Content-Security-Policy stops scripts from sending data to any other origin, and it always escapes learner and Card text before inserting it. An httpOnly refresh cookie would be safer, and is listed under *Later* in the deployment plan.

## Writing and feedback

- The editor accepts a sentence or a short paragraph. It doesn't correct text while the learner types.
- Wrap uncertain words in question marks to ask the evaluator to check that phrase, for example `Ich gehe ?zu den? Bahnhof.` If the phrase is correct, it appears as a confirmation. If it is wrong, it gets a feedback card.
- Feedback first locates the sentence and quotes the exact text. The learner can then reveal the grammar category (L3), an explanation of the rule (L4) and finally a correction (L5), one step at a time.
- After feedback, edit the draft and select **Check Revision**. Repeat until the draft has no remaining cards. **Start over** begins a fresh attempt.
- **Try** buttons load sample drafts, including a clean example and examples with uncertain phrases. `Cmd/Ctrl+Enter` submits the current draft.

## Personal Error Ledger

Each first submission records the diagnosed pattern counts in the user's error ledger. When a revision no longer contains a pattern that was flagged before, that pattern's count goes down. Revisions never add counts. Open the account button to see the top Weaknesses for the selected language. They reload after every check and whenever the language or level changes.

The ledger is kept separately for each language. It ranks treatable patterns and gives extra weight to those at or below the learner's level. **New Topic** uses those patterns to build a scenario that requires them.

## Streak

The pill next to the account button shows the learner's Streak: how many weeks in a row they had at least 3 Practice days, then this week's Practice days as three dots (`1 wk ●○○`). Hover it, or use a screen reader, for the full sentence. A Practice day is a day with at least one Revision, or with a Draft Completed (a clean first check counts). Days follow UTC, and weeks run Monday to Sunday. The week in progress adds to the Streak once it has 3 Practice days, and never breaks it before Sunday is over. The pill reloads after every check. Practice days are kept across languages and outlive the 30-day Draft purge.

## Run locally

Start the app as described in the [README](../README.md), then visit http://localhost:8000/ai/demo. To try it on a phone, open the same address from a device on your network (start the server with `--host 0.0.0.0`). Live analysis and topic generation need the database, Valkey and model credentials to be available.
