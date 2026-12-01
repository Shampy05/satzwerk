---
name: Satzwerk
description: A calm field notebook for writing German and French, where feedback arrives only after you put the pen down.
colors:
  fir-ink: "#254b3c"
  fir-ink-deep: "#1b3a2e"
  notebook-ink: "#18231d"
  bark-ink: "#3d4a42"
  lichen-grey: "#626f67"
  page-white: "#ffffff"
  margin-wash: "#fbfcf9"
  sage-paper: "#f4f6f1"
  leaf-wash: "#e8f1e9"
  rule-line: "#e3e9e3"
  stem-border: "#dce5dc"
  focus-moss: "#5e8f71"
  error-rose: "#e11d48"
  hint-amber-wash: "#fffbeb"
  hint-amber-edge: "#fde68a"
  hint-amber-ink: "#92400e"
  answer-green-wash: "#ecfdf5"
  answer-green-edge: "#a7f3d0"
  answer-green-ink: "#065f46"
  alert-wash: "#fdf1ef"
  alert-edge: "#f2cdc6"
  alert-ink: "#8a2c1f"
typography:
  display:
    fontFamily: "Georgia, 'Times New Roman', serif"
    fontSize: "28px"
    fontWeight: 400
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  draft:
    fontFamily: "Georgia, 'Times New Roman', serif"
    fontSize: "clamp(20px, 2.5vw, 25px)"
    fontWeight: 400
    lineHeight: 1.7
    letterSpacing: "-0.015em"
  title:
    fontFamily: "Inter, -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "16px"
    fontWeight: 500
    lineHeight: 1.5
  body:
    fontFamily: "Inter, -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Inter, -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "11px"
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: "0.02em"
  code:
    fontFamily: "'JetBrains Mono', monospace"
    fontSize: "12px"
    fontWeight: 500
    lineHeight: 1.4
rounded:
  segment: "7px"
  tile: "8px"
  control: "10px"
  field: "12px"
  card: "16px"
  sheet: "22px"
  pill: "999px"
spacing:
  hair: "6px"
  tight: "12px"
  base: "20px"
  sheet: "26px"
  roomy: "32px"
components:
  button-primary:
    backgroundColor: "{colors.fir-ink}"
    textColor: "{colors.page-white}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "11px 17px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.fir-ink-deep}"
  button-quiet:
    backgroundColor: "{colors.page-white}"
    textColor: "{colors.fir-ink}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "40px"
  button-quiet-hover:
    backgroundColor: "{colors.leaf-wash}"
  input-field:
    backgroundColor: "{colors.margin-wash}"
    textColor: "{colors.notebook-ink}"
    rounded: "{rounded.field}"
    padding: "0 14px"
    height: "48px"
  input-field-focus:
    backgroundColor: "{colors.page-white}"
  segment-selected:
    backgroundColor: "{colors.page-white}"
    textColor: "{colors.fir-ink}"
    rounded: "{rounded.segment}"
  sheet-writing:
    backgroundColor: "{colors.page-white}"
    rounded: "{rounded.sheet}"
  card-feedback:
    backgroundColor: "{colors.page-white}"
    rounded: "{rounded.card}"
    padding: "22px"
  rung-explanation:
    backgroundColor: "{colors.hint-amber-wash}"
    textColor: "{colors.notebook-ink}"
    rounded: "{rounded.field}"
    padding: "14px"
  rung-correction:
    backgroundColor: "{colors.answer-green-wash}"
    textColor: "{colors.answer-green-ink}"
    rounded: "{rounded.field}"
    padding: "14px"
  chip-pattern:
    backgroundColor: "#f0f5ef"
    textColor: "#315642"
    rounded: "{rounded.pill}"
    padding: "1px 7px"
  badge-streak:
    backgroundColor: "{colors.leaf-wash}"
    textColor: "{colors.fir-ink}"
    rounded: "{rounded.pill}"
    padding: "0 12px"
    height: "40px"
  word-bank-entry:
    backgroundColor: "{colors.page-white}"
    textColor: "{colors.notebook-ink}"
    rounded: "{rounded.tile}"
    padding: "6px 9px"
---

# Design System: Satzwerk

## Overview

**Creative North Star: "The Field Notebook"**

Satzwerk looks like a naturalist's notebook. A sage-tinted canvas (`sage-paper`) holds one lifted white sheet where the learner writes in a serif hand. Everything else around the sheet is a field tool: language and level switches, the Task length switch, and the button that asks for a New Writing Task. Those tools are small, quiet sans-serif pieces tinted with the same forest family. The notebook stays calm while the learner writes. Feedback appears only after the learner submits, as annotations underneath the sheet, and each one opens a little further only when the learner asks.

The palette is botanical and low in chroma. One deep conifer green, Fir Ink, marks the learner's own actions. Every neutral leans slightly green (grey-green ink, lichen greys, leaf and stem washes), so the page never reads as clinical zinc. Strong color is held back for the Card ladder: a rose underline marks where an Error is, an amber wash marks help, and green appears only once the answer is shown. Density is moderate. The sheet gets generous padding and a large serif. The controls are compact but keep phone-sized tap targets.

Depth is real but soft: paper lifted off a desk, never glass or neon. Shadows are wide, faint and tinted green.

**Key Characteristics:**
- A serif Draft (Georgia, 20–25px, line-height 1.7) on a white sheet over a sage canvas.
- Fir Ink is the only action color. Neutrals are green-tinted, never pure grey.
- The ladder carries its own color code: rose for the Error, amber for help, green for the answer.
- Soft, wide, green-tinted shadows layer the canvas, the sheet and the Cards.
- Pill-shaped status chips. Field controls have rounded-rectangle corners.

## Colors

A forest-floor palette: one conifer-green ink, lichen and leaf neutrals, and three ladder colors that appear only for feedback.

Every color below is a CSS custom property on `:root` in `src/ai/demo_html.py` (`--fir-ink`, `--lichen-grey`, …), and `web/tailwind.config.js` exposes the same names as Tailwind colors (`text-lichen-grey`, `border-rule-line`). Component classes (`.card`, `.rung-explanation`, `.notice-error`, `.code-badge`) read the variables directly.

### Primary
- **Fir Ink** (`fir-ink`): the learner's own actions. Used for Check Writing, sign-in submit, the brand mark, the selected language and level segment text, the text caret, link text and the Streak dots. Its hover state is **Fir Ink Deep** (`fir-ink-deep`).

### Neutral
- **Notebook Ink** (`notebook-ink`): all primary text, including the Draft.
- **Bark Ink** (`bark-ink`): strong secondary text, such as auth field labels, the Error Ledger heading and the rung reveal buttons.
- **Lichen Grey** (`lichen-grey`): all secondary text, including ledes, hints, footnotes, glosses, the "Sentence *n*" label and the 11px uppercase level and section labels. It passes AA on every surface in the system (5.3:1 on white, 4.8:1 on Sage Paper, 4.6:1 on Leaf Wash), so there is no lighter label grey.
- **Page White** (`page-white`): the writing sheet, auth card, feedback Cards and Word bank tiles.
- **Margin Wash** (`margin-wash`): header and footer bands of the sheet, and input fields at rest.
- **Sage Paper** (`sage-paper`): the page canvas behind everything.
- **Leaf Wash** (`leaf-wash`): hover and selected fills for quiet controls, and the Streak badge background.
- **Rule Line** (`rule-line`) and **Stem Border** (`stem-border`): hairline dividers and 1px container borders.
- **Focus Moss** (`focus-moss`): the 3px focus outline. It is 3.7:1 on white and at least 3.2:1 on every surface, including the amber and green ladder panels, and stays visibly lighter than Fir Ink so focus never reads as a selected state.

### Ladder (feedback semantics)
- **Error Rose** (`error-rose`): only the wavy underline under an L2 quote. Nothing else is rose, not even the Error Ledger, whose Weaknesses are neutral code badges.
- **Hint Amber** (`hint-amber-wash`, `hint-amber-edge`, `hint-amber-ink`): the L4 Explanation panel, the Revision banner and the Revision *n* badge. Amber means work in progress, or help the learner asked for.
- **Answer Green** (`answer-green-wash`, `answer-green-edge`, `answer-green-ink`): the L5 Correction panel, Confirmed hypothesis pills and the Completed-Draft notice. Green means something correct is now confirmed.
- **Alert** (`alert-wash`, `alert-edge`, `alert-ink`): form and request errors, on the auth screens and in the studio (the error notice, a failed Writing Task, a failed reveal and a failed Error Ledger load). This is a muted brick tone and stays separate from Error Rose.

### Named Rules
**The One Ink Rule.** Fir Ink is the only color for things the learner does. Nothing the system says (a verdict, a notice or a Card) is ever Fir Ink.

**The Ladder Color Rule.** Rose marks *where*, amber marks *help* and green marks *the answer*. Green never appears on a Card before L5 is revealed, so color never gives away whether the learner's guess is right.

**The Green Neutral Rule.** Neutrals are tinted toward green (hue around 150). Don't add Tailwind `zinc`/`gray` values in new work. The ones in the current markup are drift.

## Typography

**Display Font:** Georgia (with Times New Roman, serif)
**Body Font:** Inter (with -apple-system, BlinkMacSystemFont, sans-serif), weights 400/500/600
**Label/Mono Font:** JetBrains Mono (with monospace), weights 400/500

**Character:** the serif is the learner's handwriting and the sans is the notebook's printed furniture. Mono appears only where something is a literal: pattern codes, the verification code and the L5 Correction.

### Hierarchy
- **Display** (400, 28px, 1.2, −0.02em): headings on the auth screens ("Welcome back", "Check your email").
- **Draft** (400, clamp 20–25px, 1.7, −0.015em): the textarea where the Draft is written. It is the biggest text on the studio screen.
- **Title** (500, 16px, 1.5): the quoted Error on a Card.
- **Body** (400, 14px, 1.55): Writing Task scenario, Explanations, ledes and messages. Small UI copy uses 13px.
- **Label** (500, 11px, 0.02em, uppercase): section labels such as "Include" and "Word bank". The level label is 11px, weight 600, letter-spacing 0.07em.
- **Code** (500, 12px): pattern-code badges. The verification code input uses 24px with letter-spacing 0.45em.

### Named Rules
**The Handwriting Rule.** Only the learner's own Draft (and auth headings, which welcome them) is set in the serif. Feedback, controls and model text are always set in Inter.

**The 16px Input Rule.** Every text input is at least 16px so iOS never zooms on focus.

## Layout

There is a single centered column. The header spans up to 1120px. The studio column is at most 920px, and the auth card is at most 420px. The writing sheet is one bordered container stacked in bands: the Writing Task header band (Margin Wash), the task body, the Revision banner, the Draft (padding 27px 30px) and a footer band (Margin Wash) holding the example chips and Check Writing. Feedback Cards stack below the sheet with 12px gaps. The main column's vertical rhythm is 20px.

At 640px and below, the header wraps: the brand and account stay on top, and the language and level controls move to a full-width row. The sheet's padding tightens to 16–20px. The Task length switch and New Writing Task each fill their row, and in the sheet footer the examples sit on one row with Check Writing full width beneath them, in thumb reach. The Word bank is an auto-fill grid with 130px minimum columns.

Touch sizing follows the input, not the width: at 640px and below **or** on any coarse pointer (a phone in landscape, a tablet), every studio button, segment and the account button grow to a minimum height of 44px. A mouse-driven desktop keeps the compact sizes. Hover styles apply only under `(hover: hover)` (Tailwind's `hoverOnlyWhenSupported`), so a tap never leaves a stuck hover fill.

## Elevation & Depth

Depth comes from layered paper. The canvas is flat, the sheet and auth card lift clearly off it, and Cards and the ledger drawer sit lower. Every shadow is tinted with forest ink (`#213b2c` or `#254b3c`) at very low alpha, and they are wide and soft.

### Shadow Vocabulary
- **Sheet lift** (`box-shadow: 0 18px 55px #213b2c0d, 0 2px 8px #213b2c05`): the writing sheet and the auth card.
- **Drawer lift** (`box-shadow: 0 12px 32px #213b2c0a`): the Error Ledger drawer.
- **Card rest** (`box-shadow: 0 8px 22px #213b2c08`): feedback Cards.
- **Action glow** (`box-shadow: 0 4px 10px #254b3c1c`): Fir Ink primary buttons.
- **Mark glow** (`box-shadow: 0 5px 14px #254b3c24`): the brand mark.

### Named Rules
**The Tinted Shadow Rule.** A shadow is always forest-tinted and below 15% alpha. Never use neutral black, and never use a hard offset.

## Shapes

Corners are gently rounded and grow with the size of the container: 7px segments, 8px Word bank tiles, 10px buttons, 12px fields and ladder panels, 16px Cards, and 22px for the sheet and auth card (18px on phones). Status pieces (the account button, the Streak badge, Requirement pattern chips) are full pills. Borders are 1px green-grey hairlines. The Requirement checkbox is an outline-only 14px square with 4px corners. The brand mark is an 11px-rounded Fir Ink square holding a serif "S".

## Components

### Buttons
- **Shape:** gently rounded (10px). Auth buttons use 12px and fill the card's width.
- **Primary:** Fir Ink fill, white 13–15px medium text, Action glow, minimum height 44–48px.
- **Hover / Focus:** hover darkens to Fir Ink Deep over 0.15s. Focus shows a 3px Focus Moss outline offset by 3px. Disabled primaries drop to 0.7 opacity with a progress cursor.
- **Quiet:** white fill, 1px stem border, Fir Ink text. Hover fills with Leaf Wash. Used for Log out and New Writing Task.
- **Link:** Fir Ink text, underline at 33% alpha with a 3px offset that becomes solid on hover, minimum height 44px.

### Segmented switches
- **Style:** a track with a 2px inset holding 7px-rounded segments. The language and level switches use a light grey track. The Task length switch uses a white track with a 1px border.
- **State:** the selected segment is white (or `#f0f5ef` in the length switch) with Fir Ink text and `aria-pressed="true"`. Unselected segments use muted text.

### Chips
- **Requirement pattern chip:** a pill with a pale-sage fill and green-grey text at 11.5px, naming the Pattern (never its code).
- **Streak badge:** a 40px-tall (44px on touch) Leaf Wash pill with Fir Ink text and a row of 7px dots, filled for Practice days in the week and outlined at 40% opacity for the rest.
- **Confirmed hypothesis pill:** a mono `✓ word` pill on white with an Answer Green edge.
- **Code badge:** a mono 12px Pattern code on Sage Paper with a Stem Border hairline and 7px corners. It names the Pattern on L3 and lists the Weaknesses in the Error Ledger, and is always neutral.
- **Revision badge:** "Revision *n*" in a Hint Amber pill, matching the Revision banner.

### Cards / Containers
- **Writing sheet:** 22px corners, white, Stem Border, Sheet lift, bands in Margin Wash.
- **Feedback Card:** 16px corners, white, Rule Line border, Card rest shadow, 22px padding (`.card`).
- **Notice:** 16px corners, 16px padding, in one of three tones: Answer Green for a completed Draft, Alert for a failed request, Margin Wash for information (`.notice-success`, `.notice-error`, `.notice-info`).
- **Word bank tile:** 8px corners, white, hairline border. Shows the lemma in medium weight over the English gloss in 12px Lichen Grey.

### Inputs / Fields
- **Style:** 48px tall, 12px corners, Margin Wash fill, `#d5ded5` border, 16px text, placeholder in `#a7b1a8`.
- **Focus:** the border turns Fir Ink, the fill turns white, and a 3px Fir Ink halo appears at 12% alpha.
- **Draft textarea:** has no frame. It sits directly on the sheet in the Draft serif with a Fir Ink caret and can be resized vertically.

### Navigation
- **Header:** the brand mark and name on the left, the language and level switches in the center, and the Streak badge and account pill on the right. The account pill opens the Error Ledger drawer (`aria-expanded`). On phones, the name inside the pill hides and only the initial avatar shows.

### The Card Ladder (signature component)
Each Card opens at L2 and L1 together: a "Sentence *n*" label (with "Highlight in text" on the same row) above the quoted Error, which has an Error Rose wavy underline (1.5px thick, offset 4px). One reveal button sits below it. Each reveal adds one band:
- **L3:** a hairline divider, then a mono code badge, the Pattern name and its one-line summary.
- **L4:** a Hint Amber panel holding the Explanation in body text.
- **L5:** an Answer Green panel holding the Correction in mono.

Revealed rungs never collapse again. Reveal buttons are small 12px buttons with a trailing arrow: a pale tinted fill for L3 and L4, and a plain text link inside the amber panel for L5. They are never filled primaries, because asking for help should feel available but never be pushed.

## Do's and Don'ts

### Do:
- **Do** set the Draft in Georgia at clamp(20px, 2.5vw, 25px) with line-height 1.7, on a white sheet over Sage Paper.
- **Do** use Fir Ink (#254b3c) only for the learner's own actions and selected states (One Ink Rule).
- **Do** follow the ladder colors exactly: Error Rose underline for L2, Hint Amber panel for L4, Answer Green panel for L5.
- **Do** tint every shadow with forest ink below 15% alpha (Tinted Shadow Rule).
- **Do** give every tappable control at least 44px of height at 640px and below and on any coarse pointer, and keep text inputs at 16px or larger.
- **Do** render pattern codes and Corrections in JetBrains Mono, and everything else the system says in Inter.

### Don't:
- **Don't** show green on a Card before its L5 is revealed, or use green as decoration (Ladder Color Rule).
- **Don't** add Tailwind `zinc`/`gray` neutrals or neutral-black shadows in new work. Use the green-tinted neutral tokens.
- **Don't** set feedback, controls or model-written text in the serif. The serif belongs to the learner's Draft (Handwriting Rule).
- **Don't** use filled primary buttons for rung reveals.
- **Don't** rely on hover for any affordance. Every hover state must also have a focus-visible and a tap equivalent, and information in a `title` tooltip must also appear as visible text (the Task length caption, the Streak line in the account drawer).
- **Don't** use Error Rose for anything except the L2 underline. A failed request is Alert, and a Weakness is a neutral code badge.
