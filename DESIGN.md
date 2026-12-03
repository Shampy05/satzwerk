---
name: Satzwerk
description: A tactile retro writing workbook for German and French, where feedback arrives only after you put the pen down.
colors:
  fir-ink: "#1e425e"
  fir-ink-deep: "#132d42"
  on-fir-ink: "#faf5e8"
  notebook-ink: "#1c1915"
  bark-ink: "#3c352d"
  lichen-grey: "#5d5347"
  placeholder-ink: "#8c806f"
  page-white: "#faf5e8"
  margin-wash: "#efe6d3"
  sage-paper: "#e6dcc6"
  leaf-wash: "#e1d4ba"
  rule-line: "#cec0a5"
  stem-border: "#2a241e"
  ink-frame: "#1c1915"
  key-shadow: "#1c1915"
  paper-shadow: "#c2b396"
  brand-bg: "#1c1915"
  brand-fg: "#faf5e8"
  focus-moss: "#2b6ea3"
  error-rose: "#c4272c"
  hint-amber-wash: "#fcf1cc"
  hint-amber-edge: "#bf8f28"
  hint-amber-ink: "#6a4205"
  answer-green-wash: "#e3f1e5"
  answer-green-edge: "#38794d"
  answer-green-ink: "#144a29"
  alert-wash: "#f8e3de"
  alert-edge: "#b34637"
  alert-ink: "#791e13"
colorsDark:
  fir-ink: "#7bb3db"
  fir-ink-deep: "#98c7e8"
  on-fir-ink: "#13110e"
  notebook-ink: "#efe7d6"
  bark-ink: "#cdc2ae"
  lichen-grey: "#a69a85"
  placeholder-ink: "#7c7160"
  page-white: "#1e1b17"
  margin-wash: "#27231d"
  sage-paper: "#141210"
  leaf-wash: "#322c24"
  rule-line: "#433b31"
  stem-border: "#6b5f4e"
  ink-frame: "#6b5f4e"
  key-shadow: "#090807"
  paper-shadow: "#0b0a08"
  brand-bg: "#efe7d6"
  brand-fg: "#1b1814"
  focus-moss: "#9ed0f2"
  error-rose: "#ef6b68"
  hint-amber-wash: "#2b2313"
  hint-amber-edge: "#9a7324"
  hint-amber-ink: "#f0c46c"
  answer-green-wash: "#16281d"
  answer-green-edge: "#4a8f62"
  answer-green-ink: "#88d4a0"
  alert-wash: "#301815"
  alert-edge: "#b85344"
  alert-ink: "#f4a397"
typography:
  display:
    fontFamily: "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
    fontSize: "27px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.015em"
  draft:
    fontFamily: "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
    fontSize: "clamp(19px, 2.3vw, 23px)"
    fontWeight: 400
    lineHeight: 1.85
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.5
  body:
    fontFamily: "Inter, -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "'JetBrains Mono', 'Courier New', monospace"
    fontSize: "10.5px"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0.09em"
  code:
    fontFamily: "'JetBrains Mono', 'Courier New', monospace"
    fontSize: "12px"
    fontWeight: 500
    lineHeight: 1.4
rounded:
  segment: "2px"
  tile: "2px"
  control: "3px"
  field: "3px"
  card: "3px"
  sheet: "3px"
  pill: "2px"
spacing:
  hair: "6px"
  tight: "12px"
  base: "20px"
  sheet: "24px"
  roomy: "30px"
components:
  button-primary:
    backgroundColor: "{colors.fir-ink}"
    textColor: "{colors.on-fir-ink}"
    typography: "{typography.code}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "40px"
  button-primary-hover:
    backgroundColor: "{colors.fir-ink-deep}"
  button-quiet:
    backgroundColor: "{colors.page-white}"
    textColor: "{colors.notebook-ink}"
    rounded: "{rounded.control}"
    padding: "0 13px"
    height: "38px"
  button-quiet-hover:
    backgroundColor: "{colors.leaf-wash}"
  input-field:
    backgroundColor: "{colors.margin-wash}"
    textColor: "{colors.notebook-ink}"
    rounded: "{rounded.field}"
    padding: "0 13px"
    height: "46px"
  input-field-focus:
    backgroundColor: "{colors.page-white}"
  segment-selected:
    backgroundColor: "{colors.fir-ink}"
    textColor: "{colors.on-fir-ink}"
    rounded: "{rounded.segment}"
  sheet-writing:
    backgroundColor: "{colors.page-white}"
    rounded: "{rounded.sheet}"
  card-feedback:
    backgroundColor: "{colors.page-white}"
    rounded: "{rounded.card}"
    padding: "20px 22px"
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
    backgroundColor: "{colors.page-white}"
    textColor: "{colors.fir-ink}"
    rounded: "{rounded.pill}"
    padding: "1px 7px"
  badge-streak:
    backgroundColor: "{colors.margin-wash}"
    textColor: "{colors.fir-ink}"
    rounded: "{rounded.control}"
    padding: "0 11px"
    height: "38px"
  word-bank-entry:
    backgroundColor: "{colors.page-white}"
    textColor: "{colors.notebook-ink}"
    rounded: "{rounded.tile}"
    padding: "7px 10px"
---

# Design System: Satzwerk

## Overview

**Creative North Star: "The Retro Writing Workbook & Press Desk"**

Satzwerk looks like a mid-century European language workbook and printshop desk. A warm archival manila desk with a faint dot-ledger texture (`sage-paper`) holds a double-ruled serif masthead and one ink-framed stacked cream folio (`page-white`) where the learner writes on subtle ruled composition lines. Every surrounding tool—language and level selectors, the Task length switch, the Streak punch-counter, and the Writing Task action—behaves like a crisp mechanical key with sharp corners, solid carbon-ink borders, and a hard-offset press shadow that depresses on click.

The palette is warm archival stationery and fountain-pen ink. Deep Prussian Ink (`fir-ink`) marks the learner's own actions and selected states. Neutrals are warm sepia-parchment tones, never clinical white or cold grey. Strong color is reserved for the Card ladder: a proofreader's red-pencil wavy underline marks where an Error is, vintage ochre marks requested help, and rubber-stamp green appears only once a Correction is revealed or confirmed.

Depth is mechanical and crisp: stacked paper sheets and solid offset ink shadows, never blurry glassmorphism or floating SaaS pills.

**Key Characteristics:**
- A serif Draft (`Georgia`, `clamp(19px, 2.3vw, 23px)`, `line-height: 1.85`) over subtle scrolling ledger rule lines on archival cream paper.
- Sharp 2–3px corners, crisp 1.5–2px carbon-ink borders, and hard-offset shadows (stacked paper sheet shadow on the writing folio and auth card; tactile 2–3px key shadows on buttons).
- Monospace (`JetBrains Mono`) for mechanical controls, uppercase section headers, stamps, counters, and Corrections; classic serif for masthead, auth headings, and the learner's Draft; clean `Inter` for scenarios and explanations.
- Prussian Ink is the only action color. Ladder colors stay strictly semantic: red pencil for L2, ochre for L4, stamp green for L5.

## Colors

Every color below is a CSS custom property on `:root` in `src/ai/demo_html.py` (`--fir-ink`, `--lichen-grey`, …), and `web/tailwind.config.js` exposes the same names as Tailwind colors (`text-lichen-grey`, `border-rule-line`).

### Primary
- **Prussian Ink** (`fir-ink`, `#1e425e` light / `#7bb3db` dark): the learner's own actions and selected states. Used for Check Writing, sign-in submit, selected segment fills, the text caret, links, word-bank spine accents, and Streak counter squares. Its hover state is **Prussian Ink Deep** (`fir-ink-deep`, `#132d42` light / `#98c7e8` dark), and text drawn on top of it uses **On Fir Ink** (`on-fir-ink`, `#faf5e8` light / `#13110e` dark).

### Neutral
- **Carbon / Cream Ink** (`notebook-ink`, `#1c1915` light / `#efe7d6` dark): primary text and Draft ink.
- **Walnut Ink** (`bark-ink`, `#3c352d` light / `#cdc2ae` dark): strong secondary text, form labels, and unselected control text.
- **Aged Graphite** (`lichen-grey`, `#5d5347` light / `#a69a85` dark): secondary text, metadata, glosses, and uppercase section labels. Passes WCAG AA on every surface in both themes (light: 6.9:1 on cream paper, 6.1:1 on ledger wash, 5.4:1 on desk paper; dark: 6.1:1 on charcoal paper, 5.3:1 on umber wash, 6.9:1 on espresso desk).
- **Archival Cream / Charcoal Stock** (`page-white`, `#faf5e8` light / `#1e1b17` dark): the writing sheet, auth card, feedback Cards, popovers, and Word bank index slips.
- **Ledger Wash** (`margin-wash`, `#efe6d3` light / `#27231d` dark): header, task, and footer bands of the sheet, and resting form fields.
- **Manila / Night Desk** (`sage-paper`, `#e6dcc6` light / `#141210` dark): page canvas behind everything, paired with a faint 20px dot grid (`--desk-dot`) and a 4px top rule.
- **Parchment Hover** (`leaf-wash`, `#e1d4ba` light / `#322c24` dark): hover and active fill for quiet controls.
- **Structural Frame & Shadows** (`ink-frame` `#1c1915` / `#6b5f4e`, `key-shadow` `#1c1915` / `#090807`, `rule-line` `#cec0a5` / `#433b31`, `paper-shadow` `#c2b396` / `#0b0a08`): crisp outer ink borders, interior dashed dividers, and zero-blur offset shadows.
- **Focus Cobalt** (`focus-moss`, `#2b6ea3` light / `#9ed0f2` dark): 3px focus outline offset by 2px, meeting contrast on every surface including amber and green ladder panels.

### Ladder (feedback semantics)
- **Proofreader Red** (`error-rose`, `#c4272c` light / `#ef6b68` dark): only the wavy underline under an L2 quote.
- **Ochre Highlight** (`hint-amber-wash`, `hint-amber-edge`, `hint-amber-ink`): L4 Explanation panel, Revision banner, and Revision *n* badge.
- **Stamp Green** (`answer-green-wash`, `answer-green-edge`, `answer-green-ink`): L5 Correction panel, Confirmed hypothesis tags, Stabilizing ledger badges, and Completed-Draft notice.
- **Brick Rust** (`alert-wash`, `alert-edge`, `alert-ink`): form and request errors, kept distinct from Proofreader Red.

### Theme Toggle ("Press Desk" / "Night Desk")
Dark mode is toggled via `:root[data-theme="dark"]` (`color-scheme: dark`), persisted in `localStorage` under `satzwerk.theme` (falling back to `prefers-color-scheme: dark` when unset), and applied by a small pre-paint script in `<head>` to avoid flashes. The tactile square toggle button (`#themeToggleBtn` in the studio masthead, `#authThemeToggleBtn` on auth screens) swaps between moon and sun icons in pure CSS. The password-reset page (`src/auth/reset_page.py`) reads the same `satzwerk.theme` preference.

### Named Rules
**The One Ink Rule.** Prussian Ink is the only color for things the learner does. Nothing the system says (a verdict, a notice, or a Card) is ever Prussian Ink.

**The Ladder Color Rule.** Red marks *where*, ochre marks *help*, and green marks *the answer*. Green never appears on a Card before L5 is revealed.

**The Warm Archival Rule.** Neutrals stay warm paper and carbon ink—never sterile `#ffffff`, cold `zinc`/`gray`, or blurred dropshadows.

## Typography

**Display & Draft Font:** Georgia (with Iowan Old Style, Palatino Linotype, Times New Roman, serif)
**Body Font:** Inter (with -apple-system, BlinkMacSystemFont, sans-serif), weights 400/500/600
**Mechanical / Label / Mono Font:** JetBrains Mono (with Courier New, monospace), weights 400/500/600

### Hierarchy
- **Masthead / Display** (Georgia 700, 23–27px): studio brand name and auth screen headings.
- **Draft** (Georgia 400, `clamp(19px, 2.3vw, 23px)`, `line-height: 1.85`): the ruled composition textarea, largest body text on screen.
- **Card Quote** (Georgia 400, 18px, `line-height: 1.5`): echoes the learner's own quoted text on a feedback slip.
- **Body** (Inter 400, 14px, `line-height: 1.55`): Writing Task scenarios, Explanations, and helper copy.
- **Mechanical Controls & Labels** (JetBrains Mono 500–600, 10.5–12.5px): buttons, segmented switches, uppercase section headers, pattern stamps, counters, and L5 Corrections.

### Named Rules
**The 16px Input Rule.** Every text input is at least 16px so iOS never zooms on focus.

## Layout

The header masthead and main studio column both span up to `920px`, anchored together by a 3px double carbon-ink masthead rule. The writing sheet stacks cleanly in ink-separated bands: the Writing Task header band, the full active Writing Task band (with Requirements and Word bank index slips—no collapsed/compact toggle), the Revision banner, the ruled Draft editor, and the footer band holding the example shelf and Check Writing. Feedback Cards stack below the sheet with 12px gaps.

At `640px` and below, or on any coarse pointer, interactive studio controls grow to a minimum height of `44px`. Hover styles apply only under `(hover: hover)` (`hoverOnlyWhenSupported`).

## Elevation & Depth

Depth comes from stacked archival paper and mechanical offset shadows with zero blur:
- **Stacked folio** (`box-shadow: 5px 5px 0 0 var(--margin-wash), 5px 5px 0 2px var(--ink-frame)`): writing sheet and auth card.
- **Popover / Drawer / Dialog** (`box-shadow: 4px 4px 0 0 var(--key-shadow)` or `5px 5px 0 0 var(--key-shadow)`): popovers, Error Ledger drawer, confirm dialog.
- **Feedback slip / Notice** (`box-shadow: 3px 3px 0 0 var(--paper-shadow)`): feedback Cards and notices, paired with a 4px solid left spine.
- **Mechanical key** (`box-shadow: 2px 2px 0 0 var(--key-shadow)`, `3px 3px 0 0 var(--key-shadow)` on primaries): buttons depress cleanly on `:active` by translating `(2px, 2px)`.

## Components

### The Card Ladder (signature component)
Each feedback Card is an ink-framed proofreader's annotation slip with a 4px carbon-ink spine. It opens at L2 and L1 together: an uppercase mono `SENTENCE n` label (with `Highlight in Draft` opposite it) above the serif quoted Error with a wavy Proofreader Red underline. Each reveal adds one band and never collapses:
- **L3:** dashed rule divider, Pattern name, and one-line summary.
- **L4:** ochre-highlighted Explanation panel with a solid left border, `Show Correction →` link, and Repair-credit forfeit note.
- **L5:** stamp-green Correction panel holding the target form in `JetBrains Mono`.
