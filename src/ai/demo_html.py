from pathlib import Path

DEMO_CSS = Path(__file__).with_name("demo.css").read_text()

_DEMO_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Satzwerk</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cstyle%3E.bg%7Bfill:%231c1915%7D.fg%7Bfill:%23faf5e8%7D.ring%7Bstroke:%23faf5e8%7D@media(prefers-color-scheme:dark)%7B.bg%7Bfill:%23efe7d6%7D.fg%7Bfill:%231b1814%7D.ring%7Bstroke:%231b1814%7D%7D%3C/style%3E%3Crect width='64' height='64' rx='6' class='bg'/%3E%3Crect x='6' y='6' width='52' height='52' rx='2' fill='none' stroke-width='4' class='ring'/%3E%3Ctext x='32' y='45' text-anchor='middle' font-family='Georgia,serif' font-size='40' font-weight='700' class='fg'%3ES%3C/text%3E%3C/svg%3E">
  <link rel="preload" href="/ai/static/fonts/inter-v20-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/ai/static/fonts/jetbrains-mono-v24-latin.woff2" as="font" type="font/woff2" crossorigin>
  <script>
    (function () {
      try {
        var saved = localStorage.getItem('satzwerk.theme');
        var dark = saved === 'dark' || (!saved && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
        document.documentElement.dataset.theme = dark ? 'dark' : 'light';
      } catch (_) {}
    })();
  </script>
  <style>
    :root {
      color-scheme: light;
      --fir-ink: #1e425e;
      --fir-ink-deep: #132d42;
      --on-fir-ink: #faf5e8;
      --fir-ink-underline: rgba(30, 66, 94, 0.45);
      --notebook-ink: #1c1915;
      --bark-ink: #3c352d;
      --lichen-grey: #5d5347;
      --placeholder-ink: #8c806f;
      --page-white: #faf5e8;
      --margin-wash: #efe6d3;
      --sage-paper: #e6dcc6;
      --leaf-wash: #e1d4ba;
      --rule-line: #cec0a5;
      --stem-border: #2a241e;
      --ink-frame: #1c1915;
      --key-shadow: #1c1915;
      --paper-shadow: #c2b396;
      --slip-shadow: rgba(28, 25, 21, 0.08);
      --desk-dot: rgba(28, 25, 21, 0.11);
      --draft-rule: rgba(155, 138, 108, 0.3);
      --margin-rule: rgba(196, 39, 44, 0.24);
      --strike-line: rgba(93, 83, 71, 0.45);
      --backdrop: rgba(28, 25, 21, 0.45);
      --brand-bg: #1c1915;
      --brand-fg: #faf5e8;
      --focus-moss: #2b6ea3;
      --error-rose: #c4272c;
      --hint-amber-wash: #fcf1cc;
      --hint-amber-edge: #bf8f28;
      --hint-amber-ink: #6a4205;
      --hint-underline: rgba(106, 66, 5, 0.45);
      --answer-green-wash: #e3f1e5;
      --answer-green-edge: #38794d;
      --answer-green-ink: #144a29;
      --alert-wash: #f8e3de;
      --alert-edge: #b34637;
      --alert-ink: #791e13;
      --r-segment: 2px;
      --r-tile: 2px;
      --r-control: 3px;
      --r-field: 3px;
      --r-card: 3px;
      --r-sheet: 3px;
      --r-pill: 2px;
      --serif: Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif;
      --mono: 'JetBrains Mono', 'Courier New', monospace;
    }
    :root[data-theme="dark"] {
      color-scheme: dark;
      --fir-ink: #7bb3db;
      --fir-ink-deep: #98c7e8;
      --on-fir-ink: #13110e;
      --fir-ink-underline: rgba(123, 179, 219, 0.5);
      --notebook-ink: #efe7d6;
      --bark-ink: #cdc2ae;
      --lichen-grey: #a69a85;
      --placeholder-ink: #7c7160;
      --page-white: #1e1b17;
      --margin-wash: #27231d;
      --sage-paper: #141210;
      --leaf-wash: #322c24;
      --rule-line: #433b31;
      --stem-border: #6b5f4e;
      --ink-frame: #6b5f4e;
      --key-shadow: #090807;
      --paper-shadow: #0b0a08;
      --slip-shadow: rgba(0, 0, 0, 0.35);
      --desk-dot: rgba(235, 224, 200, 0.08);
      --draft-rule: rgba(210, 194, 164, 0.15);
      --margin-rule: rgba(239, 107, 104, 0.2);
      --strike-line: rgba(166, 154, 133, 0.5);
      --backdrop: rgba(8, 7, 6, 0.68);
      --brand-bg: #efe7d6;
      --brand-fg: #1b1814;
      --focus-moss: #9ed0f2;
      --error-rose: #ef6b68;
      --hint-amber-wash: #2b2313;
      --hint-amber-edge: #9a7324;
      --hint-amber-ink: #f0c46c;
      --hint-underline: rgba(240, 196, 108, 0.5);
      --answer-green-wash: #16281d;
      --answer-green-edge: #4a8f62;
      --answer-green-ink: #88d4a0;
      --alert-wash: #301815;
      --alert-edge: #b85344;
      --alert-ink: #f4a397;
    }
    body {
      background-color: var(--sage-paper);
      background-image: radial-gradient(var(--desk-dot) 1px, transparent 0);
      background-size: 20px 20px;
      border-top: 4px solid var(--ink-frame);
      color: var(--notebook-ink);
      -webkit-font-smoothing: antialiased;
    }
    header.studio-header {
      max-width: 920px;
      padding-top: 22px;
      padding-bottom: 16px;
      position: relative;
    }
    header.studio-header::after {
      content: '';
      position: absolute;
      left: 16px;
      right: 16px;
      bottom: 0;
      border-bottom: 3px double var(--ink-frame);
    }
    .brand-name {
      display: inline-flex;
      align-items: baseline;
      color: var(--notebook-ink);
      font-family: var(--serif);
      font-size: 27px;
      font-weight: 700;
      letter-spacing: -.025em;
      line-height: 1;
      white-space: nowrap;
    }
    .brand-mark {
      display: inline-block;
      width: 1.44em;
      height: 1.44em;
      line-height: calc(1.44em - 4px);
      text-align: center;
      margin-right: 0.16em;
      border-radius: 2px;
      border: 2px solid var(--brand-bg);
      background: var(--brand-bg);
      color: var(--brand-fg);
      font-family: var(--serif);
      font-size: 0.84em;
      font-weight: 700;
      letter-spacing: 0;
      box-shadow: inset 0 0 0 2px var(--brand-fg), 2px 2px 0 0 var(--paper-shadow);
    }
    .theme-toggle-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 38px;
      min-height: 38px;
      padding: 0;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--page-white);
      color: var(--notebook-ink);
      box-shadow: 2px 2px 0 0 var(--key-shadow);
      transition: background .12s, color .12s, transform .08s, box-shadow .08s;
    }
    .theme-toggle-btn:active { transform: translate(2px, 2px); box-shadow: none; }
    .theme-toggle-btn .icon-sun { display: none; }
    :root[data-theme="dark"] .theme-toggle-btn .icon-moon { display: none; }
    :root[data-theme="dark"] .theme-toggle-btn .icon-sun { display: block; }
    .level-picker, .streak-picker, .account-picker { position: relative; }
    .streak-picker.hidden { display: none; }
    .level-menu-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      min-height: 38px;
      padding: 0 11px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--page-white);
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 500;
      white-space: nowrap;
      box-shadow: 2px 2px 0 0 var(--key-shadow);
      transition: background .12s, transform .08s, box-shadow .08s;
    }
    .level-menu-btn:active { transform: translate(2px, 2px); box-shadow: none; }
    .level-menu-btn[aria-expanded="true"] { background: var(--leaf-wash); }
    .level-menu-sep { color: var(--lichen-grey); }
    .level-menu-cefr { color: var(--fir-ink); font-weight: 600; }
    .menu-chevron { color: var(--bark-ink); flex: none; transition: transform .15s; }
    .level-menu-btn[aria-expanded="true"] .menu-chevron,
    .example-trigger[aria-expanded="true"] .menu-chevron { transform: rotate(180deg); }
    .lang-short { display: none; }
    .level-popover, .streak-popover {
      position: absolute;
      top: calc(100% + 10px);
      right: 0;
      z-index: 30;
      width: 292px;
      padding: 16px;
      border: 2px solid var(--ink-frame);
      border-radius: var(--r-card);
      background: var(--page-white);
      box-shadow: 4px 4px 0 0 var(--key-shadow);
    }
    .level-popover.hidden, .streak-popover.hidden { display: none; }
    .segment-track {
      display: flex;
      gap: 2px;
      padding: 2px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--margin-wash);
    }
    .account-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      min-height: 38px;
      padding: 4px 11px 4px 5px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--page-white);
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 500;
      box-shadow: 2px 2px 0 0 var(--key-shadow);
      transition: background .12s, transform .08s, box-shadow .08s;
    }
    .account-btn:active { transform: translate(2px, 2px); box-shadow: none; }
    .account-btn[aria-expanded="true"] {
      background: var(--fir-ink);
      color: var(--on-fir-ink);
      box-shadow: 1px 1px 0 0 var(--key-shadow);
      transform: translate(1px, 1px);
    }
    .account-btn[aria-expanded="true"] .account-avatar { border-color: var(--on-fir-ink); }
    .account-avatar {
      width: 26px;
      height: 26px;
      border-radius: 2px;
      border: 1px solid var(--ink-frame);
      background: var(--fir-ink);
      color: var(--on-fir-ink);
      display: grid;
      place-items: center;
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
    }
    .account-name { max-width: 14ch; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .streak-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      min-height: 38px;
      padding: 0 11px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--margin-wash);
      color: var(--fir-ink);
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 600;
      white-space: nowrap;
      box-shadow: 2px 2px 0 0 var(--key-shadow);
      transition: background .12s, transform .08s, box-shadow .08s;
    }
    .streak-badge:active { transform: translate(2px, 2px); box-shadow: none; }
    .streak-badge[aria-expanded="true"] { background: var(--page-white); }
    .streak-badge.hidden { display: none; }
    .streak-dots { display: inline-flex; gap: 4px; }
    .streak-dot { width: 8px; height: 8px; border-radius: 1px; border: 1.5px solid var(--fir-ink); background: transparent; opacity: .55; }
    .streak-dot.is-on { background: var(--fir-ink); opacity: 1; }
    .quiet-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 38px;
      padding: 0 13px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--page-white);
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 500;
      box-shadow: 2px 2px 0 0 var(--key-shadow);
      transition: background .12s, transform .08s, box-shadow .08s;
    }
    .quiet-btn:active { transform: translate(2px, 2px); box-shadow: none; }

    .auth-view {
      min-height: 100vh;
      min-height: 100dvh;
      display: flex;
      justify-content: center;
      align-items: flex-start;
      padding: 56px 16px 48px;
    }
    .auth-shell { width: 100%; max-width: 430px; }
    .auth-brand { position: relative; display: flex; align-items: center; justify-content: center; gap: 11px; margin-bottom: 24px; min-height: 44px; }
    .auth-theme-toggle { position: absolute; right: 0; }
    .auth-card {
      background: var(--page-white);
      border: 2px solid var(--ink-frame);
      border-radius: var(--r-sheet);
      box-shadow: 5px 5px 0 0 var(--margin-wash), 5px 5px 0 2px var(--ink-frame);
      padding: 30px 28px 26px;
    }
    .auth-title { font-family: var(--serif); font-size: 27px; font-weight: 700; line-height: 1.2; letter-spacing: -.015em; color: var(--notebook-ink); }
    .auth-lede { margin-top: 8px; color: var(--lichen-grey); font-size: 14px; line-height: 1.55; }
    .auth-field { display: block; margin-top: 18px; }
    .auth-field > span, .auth-field > label {
      display: block;
      margin-bottom: 6px;
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 500;
      letter-spacing: .04em;
      text-transform: uppercase;
    }
    .auth-input {
      width: 100%;
      height: 46px;
      padding: 0 13px;
      border: 1.5px solid var(--bark-ink);
      border-radius: var(--r-field);
      background: var(--margin-wash);
      color: var(--notebook-ink);
      font-size: 16px;
      transition: border-color .12s, box-shadow .12s, background .12s;
    }
    .auth-input::placeholder { color: var(--placeholder-ink); }
    .auth-input:focus {
      outline: none;
      border-color: var(--fir-ink);
      background: var(--page-white);
      box-shadow: inset 3px 0 0 0 var(--fir-ink);
    }
    .auth-input.code-input { font-family: var(--mono); font-size: 24px; letter-spacing: .45em; text-align: center; padding-left: calc(13px + .45em); }
    .password-wrap { position: relative; display: flex; align-items: center; }
    .password-wrap .auth-input { padding-right: 68px; }
    .password-toggle {
      position: absolute;
      right: 6px;
      min-height: 34px;
      min-width: 52px;
      padding: 0 9px;
      border: 1px solid var(--rule-line);
      border-radius: var(--r-segment);
      background: var(--page-white);
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 500;
      transition: background .12s, border-color .12s, color .12s;
    }
    .auth-hint { margin-top: 6px; color: var(--lichen-grey); font-family: var(--mono); font-size: 11.5px; }
    .auth-primary {
      width: 100%;
      min-height: 46px;
      margin-top: 24px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--fir-ink);
      color: var(--on-fir-ink);
      font-family: var(--mono);
      font-size: 13.5px;
      font-weight: 500;
      letter-spacing: .02em;
      box-shadow: 3px 3px 0 0 var(--key-shadow);
      transition: background .12s, transform .08s, box-shadow .08s;
    }
    .auth-primary:active:not(:disabled) { transform: translate(2px, 2px); box-shadow: 1px 1px 0 0 var(--key-shadow); }
    .auth-primary:disabled { opacity: .7; cursor: progress; }
    .auth-row { margin-top: 14px; display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 4px; color: var(--lichen-grey); font-size: 13.5px; }
    .auth-link {
      min-height: 44px;
      padding: 0 4px;
      color: var(--fir-ink);
      font-weight: 500;
      text-decoration: underline;
      text-decoration-color: var(--fir-ink-underline);
      text-underline-offset: 3px;
    }
    .auth-link:disabled { opacity: .6; cursor: progress; }
    .auth-message { margin-bottom: 20px; padding: 11px 14px; border-radius: var(--r-field); border-left-width: 4px; font-size: 13.5px; line-height: 1.45; }
    .auth-message.error { background: var(--alert-wash); border: 1.5px solid var(--alert-edge); border-left: 4px solid var(--alert-ink); color: var(--alert-ink); }
    .auth-message.success { background: var(--answer-green-wash); border: 1.5px solid var(--answer-green-edge); border-left: 4px solid var(--answer-green-ink); color: var(--answer-green-ink); }
    .auth-message.info { background: var(--margin-wash); border: 1.5px solid var(--rule-line); border-left: 4px solid var(--bark-ink); color: var(--notebook-ink); }
    .auth-footnote { margin-top: 22px; text-align: center; color: var(--lichen-grey); font-size: 12.5px; line-height: 1.5; }
    .level-label { color: var(--lichen-grey); font-family: var(--mono); font-size: 10.5px; font-weight: 600; letter-spacing: .09em; text-transform: uppercase; }
    .level-help { color: var(--lichen-grey); font-family: var(--mono); font-size: 11.5px; line-height: 1.45; }
    main.studio-main { max-width: 920px; padding-top: 20px; padding-bottom: 72px; }
    .ledger-drawer {
      position: absolute;
      top: calc(100% + 10px);
      right: 0;
      z-index: 30;
      width: 400px;
      max-width: calc(100vw - 32px);
      max-height: calc(100dvh - 96px);
      overflow-y: auto;
      padding: 16px 18px;
      border: 2px solid var(--ink-frame);
      border-radius: var(--r-card);
      background: var(--page-white);
      box-shadow: 4px 4px 0 0 var(--key-shadow);
    }
    .ledger-drawer.hidden { display: none; }
    .ledger-account-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding-bottom: 12px;
      border-bottom: 1.5px solid var(--ink-frame);
    }
    .ledger-body {
      padding-top: 12px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .ledger-head {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .ledger-title {
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 600;
    }
    .ledger-window-meta {
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 10.5px;
      font-weight: 500;
      white-space: nowrap;
    }
    .ledger-window-meta.hidden { display: none; }
    .ledger-list {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .ledger-empty {
      padding: 9px 11px;
      border: 1px dashed var(--rule-line);
      border-radius: var(--r-segment);
      background: var(--margin-wash);
      color: var(--lichen-grey);
      font-size: 12px;
      line-height: 1.45;
    }
    .ledger-stabilizing {
      padding-top: 10px;
      border-top: 1px dashed var(--rule-line);
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .ledger-stabilizing.hidden { display: none; }
    .writing-sheet {
      background: var(--page-white);
      border-radius: var(--r-sheet);
      border: 2px solid var(--ink-frame);
      box-shadow: 5px 5px 0 0 var(--margin-wash), 5px 5px 0 2px var(--ink-frame);
      overflow: hidden;
    }
    .sheet-header {
      background: var(--margin-wash);
      border-bottom: 1.5px solid var(--ink-frame);
      padding: 12px 24px;
    }
    .sheet-band-title {
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 600;
      letter-spacing: .09em;
      text-transform: uppercase;
    }
    .sheet-task {
      padding: 16px 24px 18px;
      background: var(--margin-wash);
      border-bottom: 1.5px solid var(--ink-frame);
    }
    .task-toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
      padding-bottom: 10px;
      border-bottom: 1px dashed var(--rule-line);
    }
    .task-summary-meta {
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 500;
      letter-spacing: .04em;
      text-transform: uppercase;
    }
    .exam-tag {
      padding: 1px 6px;
      border: 1px solid var(--rule-line);
      border-radius: var(--r-segment);
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 500;
      white-space: nowrap;
    }
    .task-tool-actions { display: inline-flex; align-items: center; gap: 6px; }
    .task-tool-btn {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      min-height: 28px;
      padding: 0 9px;
      border: 1px solid var(--ink-frame);
      border-radius: var(--r-tile);
      background: var(--page-white);
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 500;
      box-shadow: 1.5px 1.5px 0 0 var(--key-shadow);
      transition: background .12s, color .12s, transform .08s, box-shadow .08s;
    }
    .task-tool-btn:active { transform: translate(1.5px, 1.5px); box-shadow: none; }
    #promptText em, .requirement-body em {
      font-family: var(--serif);
      font-style: italic;
      font-size: 1.06em;
    }
    .sheet-editor {
      position: relative;
      padding: 24px 28px 18px 54px;
      background: var(--page-white);
    }
    .sheet-editor::before {
      content: '';
      position: absolute;
      left: 36px;
      top: 0;
      bottom: 0;
      width: 3px;
      border-left: 1px solid var(--margin-rule);
      border-right: 1px solid var(--margin-rule);
      pointer-events: none;
    }
    .empty-state-guide {
      margin-top: 8px;
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 11.5px;
      line-height: 1.45;
    }
    .empty-state-guide.hidden { display: none; }
    .editor-tools {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      padding: 8px 28px 12px;
      border-top: 1px dashed var(--rule-line);
      background: var(--page-white);
    }
    .diacritic-strip {
      display: flex;
      align-items: center;
      gap: 5px;
      min-width: 0;
    }
    .diacritic-keys {
      display: flex;
      align-items: center;
      gap: 4px;
      flex-wrap: wrap;
    }
    .editor-tool-key {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex: none;
      min-width: 30px;
      min-height: 30px;
      padding: 0 7px;
      border: 1px solid var(--rule-line);
      border-bottom: 2px solid var(--ink-frame);
      border-radius: var(--r-tile);
      background: var(--margin-wash);
      color: var(--notebook-ink);
      font-family: var(--serif);
      font-size: 14px;
      font-weight: 500;
      line-height: 1;
      transition: background .1s, border-color .1s, color .1s, transform .06s;
    }
    .editor-tool-key:active { transform: translateY(1px); border-bottom-width: 1px; }
    .editor-tool-shift {
      font-family: var(--mono);
      font-size: 12px;
      color: var(--bark-ink);
    }
    .editor-tool-shift[aria-pressed="true"] {
      background: var(--fir-ink);
      border-color: var(--ink-frame);
      color: var(--on-fir-ink);
    }
    .editor-tool-hypothesis {
      margin-left: auto;
      gap: 5px;
      padding: 0 9px;
      border-color: var(--ink-frame);
      background: var(--page-white);
      color: var(--fir-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 500;
      white-space: nowrap;
    }
    .draft-spotlight {
      margin-bottom: 16px;
      padding: 12px 14px;
      border: 1.5px solid var(--ink-frame);
      border-left: 4px solid var(--fir-ink);
      border-radius: var(--r-field);
      background: var(--margin-wash);
    }
    .draft-spotlight-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
    }
    .draft-spotlight-actions { display: inline-flex; align-items: center; gap: 4px; }
    .draft-spotlight-body { margin-top: 6px; color: var(--notebook-ink); font-family: var(--serif); font-size: 16px; line-height: 1.55; }
    .sheet-footer {
      padding: 14px 24px;
      background: var(--margin-wash);
      border-top: 1.5px solid var(--ink-frame);
    }
    .word-counter {
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 500;
      white-space: nowrap;
    }
    .card-locate-note { color: var(--lichen-grey); font-family: var(--mono); font-size: 11.5px; line-height: 1.45; }
    #draftInput {
      min-height: 180px;
      color: var(--notebook-ink);
      font-family: var(--serif);
      font-size: clamp(19px, 2.3vw, 23px);
      line-height: 1.85;
      letter-spacing: -.01em;
      caret-color: var(--fir-ink);
      background-image: repeating-linear-gradient(
        to bottom,
        transparent 0,
        transparent calc(1.85em - 1px),
        var(--draft-rule) calc(1.85em - 1px),
        var(--draft-rule) 1.85em
      );
      background-attachment: local;
    }
    #draftInput::placeholder { color: var(--placeholder-ink); font-style: italic; }
    #draftInput:focus { outline: none; }
    .task-section-label {
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: .09em;
      text-transform: uppercase;
    }
    .requirement {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      cursor: pointer;
      font-size: 13.5px;
      line-height: 1.55;
      color: var(--notebook-ink);
    }
    .requirement-check {
      appearance: none;
      flex: none;
      width: 16px;
      height: 16px;
      margin-top: 3px;
      border: 1.5px solid var(--ink-frame);
      border-radius: 2px;
      background: var(--page-white);
      display: inline-grid;
      place-content: center;
      cursor: pointer;
      transition: background .12s, border-color .12s;
    }
    .requirement-check::after {
      content: '';
      width: 9px;
      height: 5px;
      border-left: 2px solid var(--on-fir-ink);
      border-bottom: 2px solid var(--on-fir-ink);
      transform: rotate(-45deg) translate(.5px, -.5px) scale(0);
      transition: transform .1s;
    }
    .requirement-check:checked {
      background: var(--fir-ink);
      border-color: var(--ink-frame);
    }
    .requirement-check:checked::after {
      transform: rotate(-45deg) translate(.5px, -.5px) scale(1);
    }
    .requirement-checked .requirement-body {
      color: var(--lichen-grey);
      text-decoration: line-through;
      text-decoration-color: var(--strike-line);
    }
    .requirement-checked .requirement-pattern {
      display: inline-block;
      text-decoration: none;
      opacity: .75;
    }
    .requirement-pattern {
      display: inline-block;
      margin-left: 7px;
      padding: 1px 7px;
      border: 1px solid var(--rule-line);
      border-radius: var(--r-pill);
      background: var(--page-white);
      color: var(--fir-ink);
      font-family: var(--mono);
      font-size: 11px;
      max-width: 100%;
    }
    .word-bank-toggle {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      min-height: 32px;
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: .09em;
      text-transform: uppercase;
    }
    .word-bank-toggle .menu-chevron { color: currentColor; }
    .word-bank-toggle[aria-expanded="true"] { color: var(--bark-ink); }
    .word-bank-toggle[aria-expanded="true"] .menu-chevron { transform: rotate(180deg); }
    .word-bank {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
      gap: 8px;
    }
    .word-bank-entry {
      padding: 7px 10px;
      border: 1px solid var(--rule-line);
      border-left: 3px solid var(--fir-ink);
      border-radius: var(--r-tile);
      background: var(--page-white);
      box-shadow: 2px 2px 0 0 var(--slip-shadow);
      font-size: 13px;
      line-height: 1.35;
    }
    .word-bank-entry .lemma { color: var(--notebook-ink); font-weight: 600; }
    .word-bank-entry .gloss { color: var(--lichen-grey); font-family: var(--mono); font-size: 11px; margin-top: 1px; }
    .text-type-wrap { position: relative; display: inline-flex; align-items: center; }
    .text-type-wrap .menu-chevron { position: absolute; right: 10px; pointer-events: none; }
    .text-type-select {
      appearance: none;
      -webkit-appearance: none;
      min-height: 36px;
      padding: 0 30px 0 11px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--page-white);
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 500;
      cursor: pointer;
    }
    .length-switch {
      display: inline-flex;
      gap: 2px;
      padding: 2px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--page-white);
    }
    .length-switch button {
      min-height: 30px;
      padding: 0 10px;
      border-radius: var(--r-segment);
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 500;
      transition: background .12s, color .12s;
    }
    .length-switch button[aria-pressed="true"] {
      background: var(--fir-ink);
      color: var(--on-fir-ink);
      font-weight: 500;
    }
    #analyzeBtn {
      min-height: 40px;
      background: var(--fir-ink);
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      padding: 0 16px;
      color: var(--on-fir-ink);
      font-family: var(--mono);
      font-size: 12.5px;
      font-weight: 500;
      letter-spacing: .02em;
      box-shadow: 3px 3px 0 0 var(--key-shadow);
      transition: background .12s, transform .08s, box-shadow .08s;
    }
    #analyzeBtn:active:not(:disabled) { transform: translate(2px, 2px); box-shadow: 1px 1px 0 0 var(--key-shadow); }
    #analyzeBtn:disabled { opacity: .7; cursor: progress; }
    #promptBtn {
      min-height: 36px;
      padding: 0 12px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--page-white);
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 500;
      box-shadow: 2px 2px 0 0 var(--key-shadow);
      transition: background .12s, transform .08s, box-shadow .08s;
    }
    #promptBtn:active:not(:disabled) { transform: translate(2px, 2px); box-shadow: none; }
    #promptBtn:disabled { opacity: .7; cursor: progress; }
    .lang-btn, .cefr-btn {
      min-height: 34px;
      padding: 0 10px;
      border-radius: var(--r-segment);
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 500;
      transition: background .12s, color .12s;
    }
    .lang-btn.is-selected, .cefr-btn.is-selected {
      background: var(--fir-ink);
      color: var(--on-fir-ink);
      font-weight: 600;
    }
    .error-underline {
      text-decoration: underline;
      text-decoration-color: var(--error-rose);
      text-decoration-style: wavy;
      text-decoration-thickness: 1.75px;
      text-underline-offset: 4px;
    }
    .card {
      padding: 20px 22px;
      border: 1.5px solid var(--ink-frame);
      border-left: 4px solid var(--ink-frame);
      border-radius: var(--r-card);
      background: var(--page-white);
      box-shadow: 3px 3px 0 0 var(--paper-shadow);
      transition: background .15s, border-color .15s;
    }
    .card.is-edited {
      border-left-color: var(--rule-line);
      background: var(--margin-wash);
    }
    .card.is-edited .card-quote { color: var(--lichen-grey); }
    .card.is-edited .error-underline { text-decoration-color: var(--lichen-grey); }
    .card-edited-badge {
      display: inline-flex;
      align-items: center;
      padding: 1px 6px;
      border: 1px dashed var(--ink-frame);
      border-radius: var(--r-segment);
      background: var(--page-white);
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 10.5px;
      font-weight: 500;
      letter-spacing: .03em;
      white-space: nowrap;
    }
    .card-edited-badge.hidden { display: none; }
    .card-new-badge {
      display: inline-flex;
      align-items: center;
      padding: 1px 6px;
      border: 1px solid var(--ink-frame);
      border-radius: var(--r-segment);
      background: var(--margin-wash);
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 10.5px;
      font-weight: 500;
      letter-spacing: .03em;
      white-space: nowrap;
    }
    .card-new-note {
      color: var(--lichen-grey);
      font-size: 12px;
      line-height: 1.5;
    }
    .card-sentence {
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 600;
      letter-spacing: .07em;
      text-transform: uppercase;
    }
    .card-quote { color: var(--notebook-ink); font-family: var(--serif); font-size: 18px; font-weight: 400; line-height: 1.5; }
    .card-ladder {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 5px;
      margin: 0;
      padding: 6px 0 0;
      list-style: none;
    }
    .ladder-step {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 7px;
      border: 1px dashed var(--rule-line);
      border-radius: var(--r-segment);
      background: transparent;
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 10.5px;
      font-weight: 500;
      letter-spacing: .02em;
      line-height: 1.35;
      white-space: nowrap;
    }
    .ladder-code { font-weight: 600; }
    .ladder-step.is-reached {
      border-style: solid;
      border-color: var(--bark-ink);
      background: var(--margin-wash);
      color: var(--notebook-ink);
    }
    .ladder-step.is-current {
      border-color: var(--ink-frame);
      font-weight: 600;
    }
    .ladder-step.is-hint {
      border-color: var(--hint-amber-edge);
      background: var(--hint-amber-wash);
      color: var(--hint-amber-ink);
    }
    .ladder-step.is-answer {
      border-color: var(--answer-green-edge);
      background: var(--answer-green-wash);
      color: var(--answer-green-ink);
    }
    .card-tool {
      padding: 4px 9px;
      border: 1px solid transparent;
      border-radius: var(--r-tile);
      color: var(--bark-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 500;
      transition: background .12s, color .12s, border-color .12s;
    }
    .card-header-tool { margin-right: -10px; }
    .rung-reveal {
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-tile);
      background: var(--margin-wash);
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 500;
      box-shadow: 2px 2px 0 0 var(--paper-shadow);
      transition: background .12s, color .12s, transform .08s, box-shadow .08s;
    }
    .rung-reveal:active { transform: translate(1.5px, 1.5px); box-shadow: none; }
    .rung-category {
      display: flex;
      flex-direction: column;
      gap: 8px;
      padding-top: 12px;
      border-top: 1px dashed var(--rule-line);
    }
    .weakness-badge {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 6px 10px;
      width: 100%;
      padding: 7px 10px;
      border: 1px solid var(--rule-line);
      border-left: 3px solid var(--ink-frame);
      border-radius: var(--r-segment);
      background: var(--margin-wash);
      color: var(--notebook-ink);
      font-size: 12.5px;
      font-weight: 500;
      line-height: 1.4;
    }
    .weakness-badge.is-stabilizing {
      border-color: var(--answer-green-edge);
      border-left-color: var(--answer-green-ink);
      background: var(--answer-green-wash);
      color: var(--answer-green-ink);
    }
    .ledger-pattern {
      display: inline-flex;
      align-items: baseline;
      gap: 6px;
      min-width: 0;
      font-size: 12.5px;
      font-weight: 500;
    }
    .ledger-cefr {
      padding: 0 4px;
      border: 1px solid var(--rule-line);
      border-radius: var(--r-segment);
      background: var(--page-white);
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 10px;
      font-weight: 600;
      line-height: 1.45;
      flex: none;
    }
    .weakness-badge.is-stabilizing .ledger-cefr {
      border-color: var(--answer-green-edge);
      color: var(--answer-green-ink);
    }
    .weakness-meta {
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 10.5px;
      font-weight: 500;
      white-space: nowrap;
      margin-left: auto;
    }
    .weakness-meta.is-caution {
      color: var(--hint-amber-ink);
      font-weight: 600;
    }
    .weakness-badge.is-stabilizing .weakness-meta {
      color: var(--answer-green-ink);
      opacity: .85;
    }
    .ledger-section-label {
      color: var(--lichen-grey);
      font-family: var(--mono);
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: .08em;
      text-transform: uppercase;
    }
    .rung-explanation, .rung-correction { padding: 14px; border: 1.5px solid; border-left-width: 3.5px; border-radius: var(--r-field); }
    .rung-explanation { border-color: var(--hint-amber-edge); border-left-color: var(--hint-amber-ink); background: var(--hint-amber-wash); }
    .rung-correction { border-color: var(--answer-green-edge); border-left-color: var(--answer-green-ink); background: var(--answer-green-wash); }
    .rung-label { font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: .07em; text-transform: uppercase; }
    .rung-explanation .rung-label, .rung-answer-link { color: var(--hint-amber-ink); }
    .rung-correction .rung-label, .rung-correction-text { color: var(--answer-green-ink); }
    .rung-answer-link {
      border-radius: var(--r-segment);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 600;
      text-decoration: underline;
      text-decoration-color: var(--hint-underline);
      text-underline-offset: 3px;
    }
    .rung-forfeit-note { color: var(--hint-amber-ink); font-family: var(--mono); font-size: 11.5px; line-height: 1.45; }
    .rung-forfeit-settled { color: var(--answer-green-ink); font-family: var(--mono); font-size: 11.5px; line-height: 1.45; }
    .revision-banner {
      border-bottom: 1.5px solid var(--hint-amber-edge);
      background: var(--hint-amber-wash);
      color: var(--hint-amber-ink);
      font-family: var(--mono);
    }
    .banner-link { color: inherit; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }
    .attempt-badge {
      padding: 3px 9px;
      border: 1.5px solid var(--hint-amber-edge);
      border-radius: var(--r-pill);
      background: var(--hint-amber-wash);
      color: var(--hint-amber-ink);
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 600;
    }
    .confirmed-banner {
      padding: 10px 14px;
      border: 1.5px solid var(--answer-green-edge);
      border-left: 3.5px solid var(--answer-green-ink);
      border-radius: var(--r-field);
      background: var(--answer-green-wash);
      color: var(--answer-green-ink);
      font-family: var(--mono);
      font-size: 12px;
    }
    .confirmed-banner.hidden, .writing-sheet .confirmed-banner.hidden { display: none; }
    .hypothesis-pill {
      display: inline-block;
      padding: 2px 8px;
      border: 1px solid var(--answer-green-edge);
      border-radius: var(--r-pill);
      background: var(--page-white);
      color: var(--answer-green-ink);
      font-family: var(--mono);
      font-size: 12px;
    }
    .notice {
      padding: 16px;
      border: 1.5px solid;
      border-left-width: 4px;
      border-radius: var(--r-card);
      box-shadow: 3px 3px 0 0 var(--paper-shadow);
      font-size: 14px;
      line-height: 1.5;
    }
    .notice-success { border-color: var(--answer-green-edge); border-left-color: var(--answer-green-ink); background: var(--answer-green-wash); color: var(--answer-green-ink); }
    .notice-error { border: 1.5px solid var(--alert-edge); border-left: 4px solid var(--alert-ink); background: var(--alert-wash); color: var(--alert-ink); }
    .notice-info { border: 1.5px solid var(--ink-frame); border-left: 4px solid var(--fir-ink); background: var(--page-white); color: var(--notebook-ink); }
    .notice-complete {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }
    .completion-cta { background: var(--page-white); }
    .editor-hint { color: var(--lichen-grey); font-family: var(--mono); font-size: 11.5px; line-height: 1.45; }
    .syntax-chip {
      padding: 1px 6px;
      border: 1px solid var(--ink-frame);
      border-radius: var(--r-segment);
      background: var(--page-white);
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 11.5px;
    }
    button { -webkit-tap-highlight-color: transparent; }
    .is-checking {
      opacity: .55;
      pointer-events: none;
      transition: opacity .15s;
    }
    .draft-examples.hidden { display: none; }
    .example-trigger {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      min-height: 40px;
      padding: 0 12px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--page-white);
      color: var(--notebook-ink);
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 500;
      white-space: nowrap;
      box-shadow: 2px 2px 0 0 var(--key-shadow);
      transition: background .12s, border-color .12s, transform .08s, box-shadow .08s;
    }
    .example-trigger:active { transform: translate(2px, 2px); box-shadow: none; }
    .example-trigger[aria-expanded="true"] {
      background: var(--leaf-wash);
      color: var(--fir-ink);
    }
    .examples-shelf {
      margin-top: 14px;
      padding-top: 14px;
      border-top: 1px dashed var(--rule-line);
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 10px;
    }
    .examples-shelf.hidden { display: none; }
    .example-card {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 4px;
      padding: 11px 12px;
      border: 1.5px solid var(--rule-line);
      border-radius: var(--r-control);
      background: var(--page-white);
      text-align: left;
      transition: background .12s, border-color .12s, box-shadow .12s;
    }
    .example-card-head {
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }
    .example-card-title { color: var(--fir-ink); font-family: var(--mono); font-size: 12px; font-weight: 600; }
    .example-card-arrow { color: var(--lichen-grey); font-family: var(--mono); font-size: 12px; transition: transform .12s, color .12s; }
    .example-card-desc { color: var(--lichen-grey); font-size: 11.5px; line-height: 1.4; }
    .example-card-preview {
      margin-top: 3px;
      color: var(--notebook-ink);
      font-family: var(--serif);
      font-size: 13px;
      line-height: 1.45;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    .confirm-backdrop {
      position: fixed;
      inset: 0;
      z-index: 50;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
      background: var(--backdrop);
    }
    .confirm-backdrop.hidden { display: none; }
    .confirm-dialog {
      width: 100%;
      max-width: 410px;
      padding: 22px;
      border: 2px solid var(--ink-frame);
      border-radius: var(--r-card);
      background: var(--page-white);
      box-shadow: 5px 5px 0 0 var(--key-shadow);
    }
    .confirm-title {
      color: var(--notebook-ink);
      font-family: var(--serif);
      font-size: 19px;
      font-weight: 700;
      line-height: 1.35;
    }
    .confirm-body {
      margin-top: 8px;
      color: var(--lichen-grey);
      font-size: 14px;
      line-height: 1.55;
    }
    .confirm-actions {
      margin-top: 20px;
      display: flex;
      justify-content: flex-end;
      gap: 10px;
      flex-wrap: wrap;
    }
    .confirm-primary {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 38px;
      padding: 0 15px;
      border: 1.5px solid var(--ink-frame);
      border-radius: var(--r-control);
      background: var(--fir-ink);
      color: var(--on-fir-ink);
      font-family: var(--mono);
      font-size: 12.5px;
      font-weight: 500;
      box-shadow: 2px 2px 0 0 var(--key-shadow);
      transition: background .12s, transform .08s, box-shadow .08s;
    }
    .confirm-primary:active { transform: translate(2px, 2px); box-shadow: none; }
    #noticeBanner, #resultsSection { scroll-margin-top: 12px; }
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible, [data-rung]:focus-visible {
      outline: 3px solid var(--focus-moss);
      outline-offset: 2px;
    }
    @media (hover: hover) {
      .account-btn:not([aria-expanded="true"]):hover, .level-menu-btn:hover, .theme-toggle-btn:hover, .quiet-btn:hover, #promptBtn:hover, .task-tool-btn:hover { background: var(--leaf-wash); color: var(--notebook-ink); }
      .lang-btn:not(.is-selected):hover, .cefr-btn:not(.is-selected):hover, .length-switch button[aria-pressed="false"]:hover { background: var(--leaf-wash); color: var(--notebook-ink); }
      .streak-badge:hover { background: var(--page-white); }
      .example-trigger:hover { background: var(--leaf-wash); }
      .example-card:hover { background: var(--margin-wash); border-color: var(--ink-frame); box-shadow: 2px 2px 0 0 var(--key-shadow); }
      .example-card:hover .example-card-arrow { color: var(--fir-ink); transform: translateX(2px); }
      .auth-primary:hover, #analyzeBtn:hover, .confirm-primary:hover { background: var(--fir-ink-deep); }
      .auth-link:hover { text-decoration-color: var(--fir-ink); }
      .card-tool:hover { background: var(--margin-wash); border-color: var(--rule-line); color: var(--notebook-ink); }
      .password-toggle:hover { background: var(--leaf-wash); border-color: var(--ink-frame); color: var(--notebook-ink); }
      .editor-tool-key:not([aria-pressed="true"]):hover { background: var(--leaf-wash); border-color: var(--ink-frame); }
      .rung-reveal:hover { background: var(--leaf-wash); color: var(--notebook-ink); }
      .rung-answer-link:hover { text-decoration-color: var(--hint-amber-ink); }
      .banner-link:hover { text-decoration-thickness: 2px; }
    }
    @media (max-width: 640px), (pointer: coarse) {
      .lang-btn, .cefr-btn { min-height: 44px; padding-left: 12px; padding-right: 12px; font-size: 13px; }
      .length-switch button { min-height: 44px; padding: 0 8px; font-size: 12px; }
      .text-type-select { min-height: 51px; font-size: 13px; }
      .word-bank-toggle { min-height: 44px; font-size: 11.5px; }
      .level-menu-btn, .task-tool-btn, .theme-toggle-btn, .account-btn, .quiet-btn, .streak-badge, .confirm-primary { min-height: 44px; }
      .theme-toggle-btn { min-width: 44px; }
      .account-avatar { width: 32px; height: 32px; }
      .requirement { min-height: 44px; padding: 6px 0; }
      .shortcut-hint { display: none; }
      #draftInput { resize: none; min-height: 142px; max-height: 50dvh; }
      .card-tool:not(.hidden) {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0 10px;
        border-color: var(--ink-frame);
        background: var(--page-white);
        color: var(--notebook-ink);
        box-shadow: 1.5px 1.5px 0 0 var(--key-shadow);
      }
      .card-tool:active { transform: translate(1.5px, 1.5px); box-shadow: none; }
      .card-tool.card-header-tool { margin-right: 0; }
      .example-card { border-color: var(--bark-ink); box-shadow: 1.5px 1.5px 0 0 var(--paper-shadow); }
      .editor-tool-key { min-width: 40px; min-height: 44px; font-size: 15px; }
      .editor-tool-hypothesis { font-size: 12px; padding: 0 11px; }
      #analyzeBtn, #promptBtn, #cardsContainer button, #revisionBanner button,
      .sheet-editor button, .editor-tools button, .sheet-footer button { min-height: 44px; }
    }
    @media (max-width: 640px) {
      header.studio-header { padding-top: 12px; padding-bottom: 11px; flex-wrap: nowrap; gap: 8px; }
      header.studio-header .header-account { gap: 6px; }
      .brand-name { font-size: 22px; }
      .level-picker, .streak-picker, .account-picker { position: static; }
      .level-popover, .streak-popover, .ledger-drawer { left: 16px; right: 16px; top: calc(100% + 6px); width: auto; max-width: none; max-height: calc(100dvh - 80px); overflow-y: auto; }
      .level-menu-btn { padding: 0 8px; gap: 4px; font-size: 11.5px; }
      .streak-badge { padding: 0 8px; gap: 5px; font-size: 11.5px; }
      .streak-badge .streak-dots { gap: 3px; }
      .streak-badge .streak-dot { width: 7px; height: 7px; }
      .account-btn { padding: 4px; min-width: 44px; justify-content: center; }
      .account-name { display: none; }
      main.studio-main { padding-top: 14px; padding-bottom: 48px; }
      .ledger-drawer { padding: 14px 16px; box-shadow: 3px 3px 0 0 var(--key-shadow); }
      .auth-view { padding-top: 28px; padding-bottom: 36px; }
      .auth-card { padding: 22px 18px 20px; box-shadow: 3px 3px 0 0 var(--margin-wash), 3px 3px 0 1.5px var(--ink-frame); }
      .auth-title { font-size: 24px; }
      .writing-sheet { box-shadow: 3px 3px 0 0 var(--margin-wash), 3px 3px 0 1.5px var(--ink-frame); }
      .writing-sheet .sheet-header {
        display: grid;
        grid-template-columns: minmax(0, 1fr) auto;
        align-items: center;
        gap: 10px 8px;
        padding: 12px 16px;
      }
      .sheet-header .task-controls { display: contents; }
      #promptBtn { grid-column: 2; grid-row: 1; justify-self: end; flex: none; padding: 0 12px; }
      .text-type-wrap { grid-column: 1; grid-row: 2; width: 100%; min-width: 0; }
      .text-type-select { width: 100%; min-width: 0; padding: 0 26px 0 10px; text-overflow: ellipsis; }
      .length-switch { grid-column: 2; grid-row: 2; justify-self: end; }
      .sheet-task { padding: 12px 16px 14px; }
      .task-toolbar { align-items: flex-start; }
      .task-tool-actions { margin-left: auto; }
      .requirement-pattern { display: block; width: fit-content; margin-left: 0; margin-top: 5px; }
      #revisionBanner { padding: 10px 16px; }
      .sheet-editor { padding: 16px 16px 12px; }
      .sheet-editor::before { display: none; }
      .editor-tools { flex-wrap: nowrap; gap: 8px; padding: 8px 16px 10px; }
      .diacritic-strip { flex: 1 1 auto; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding-bottom: 2px; }
      .diacritic-strip::-webkit-scrollbar { display: none; }
      .diacritic-keys { flex-wrap: nowrap; }
      .hypothesis-btn-label { display: none; }
      .draft-spotlight { margin-bottom: 12px; padding: 10px 12px; }
      .draft-spotlight-actions { margin-left: auto; gap: 6px; }
      .writing-sheet .confirmed-banner:not(.hidden) { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin: 0 16px 14px; }
      .sheet-footer { padding: 12px 16px; }
      .editor-hint { text-wrap: balance; }
      .footer-bar { flex-direction: column; align-items: stretch; gap: 10px; }
      .draft-examples:not(.hidden) { flex: 1 1 0; display: flex; }
      .example-trigger { flex: 1 1 auto; }
      .sheet-footer .draft-actions { margin-left: 0; width: 100%; flex-wrap: wrap; }
      .draft-actions .word-counter { flex: 1 1 auto; }
      .draft-actions #analyzeBtn { flex: 1 1 0; justify-content: center; font-size: 14px; }
      .draft-actions #examplesWrap.hidden ~ #analyzeBtn { flex: 1 0 100%; }
      .examples-shelf { grid-template-columns: 1fr; gap: 8px; }
      .card { padding: 16px; }
      .rung-explanation, .rung-correction { padding: 12px; }
      .card .rung3-head { display: contents; }
      .card .rung3-summary { order: 1; }
      .card .rung3-head .rung-reveal { order: 2; margin-top: 2px; }
      .card .rung-reveal:not(.hidden) { display: inline-flex; align-items: center; justify-content: center; width: 100%; }
      .notice-complete .completion-cta { width: 100%; }
      .confirm-dialog { padding: 18px; max-height: calc(100dvh - 32px); overflow-y: auto; }
      .confirm-actions > button { flex: 1 1 auto; justify-content: center; }
    }
    @media (max-width: 520px) {
      .lang-full { display: none; }
      .lang-short { display: inline; }
      .ladder-step:not(.is-current) .ladder-name { display: none; }
    }
    @media (max-width: 480px) {
      header.studio-header, main.studio-main { padding-left: 14px; padding-right: 14px; }
      header.studio-header::after { left: 14px; right: 14px; }
      .level-popover, .streak-popover, .ledger-drawer { left: 14px; right: 14px; }
      .writing-sheet .sheet-header, .sheet-task, #revisionBanner, .sheet-editor, .editor-tools, .sheet-footer { padding-left: 14px; padding-right: 14px; }
      .writing-sheet .confirmed-banner { margin-left: 14px; margin-right: 14px; }
      .word-bank { grid-template-columns: repeat(auto-fill, minmax(128px, 1fr)); }
      .exam-tag { white-space: normal; }
      .editor-hint { font-size: 11px; }
      .word-counter { white-space: normal; }
    }
    @media (max-width: 380px) {
      header.studio-header .header-account { gap: 4px; }
      .brand-name { font-size: 20.5px; }
      .level-menu-btn { padding: 0 7px; font-size: 11px; }
      .streak-badge { padding: 0 7px; gap: 4px; font-size: 11px; }
      .length-switch button { padding: 0 7px; font-size: 11.5px; }
      .text-type-select { font-size: 12px; padding: 0 24px 0 8px; }
    }
    @media (max-width: 359px) {
      .streak-badge .streak-dots { display: none; }
      .brand-name { font-size: 19.5px; }
      .text-type-wrap { grid-column: 1 / -1; grid-row: 2; }
      .length-switch { grid-column: 1 / -1; grid-row: 3; width: 100%; justify-self: stretch; }
      .length-switch button { flex: 1 1 0; }
    }
    .hidden-rung {
      display: none !important;
    }
    .learner-text, .requirement, .word-bank-entry, #promptText, #noticeBanner, #taskError {
      overflow-wrap: anywhere;
    }
    [data-rung]:focus:not(:focus-visible) { outline: none; }
    .inline-error { color: var(--alert-ink); font-size: 12.5px; line-height: 1.45; }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
      .animate-spin, .animate-pulse { animation: none !important; }
    }
  </style>
  <style>__DEMO_CSS__</style>
</head>
<body class="min-h-screen font-sans">

  <main id="authView" class="auth-view hidden">
    <div class="auth-shell">
      <div class="auth-brand">
        <span class="brand-name"><span class="brand-mark">S</span>atzwerk</span>
        <button
          id="authThemeToggleBtn"
          type="button"
          onclick="toggleTheme()"
          aria-pressed="false"
          aria-label="Switch to dark mode"
          title="Switch to dark mode"
          class="theme-toggle-btn auth-theme-toggle"
        >
          <svg class="icon-moon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
          </svg>
          <svg class="icon-sun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4"></circle>
            <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path>
          </svg>
        </button>
      </div>

      <div class="auth-card">
        <p id="authMessage" class="auth-message hidden" role="status" aria-live="polite"></p>

        <form data-panel="signin" class="auth-panel" onsubmit="submitSignIn(event)">
          <h1 class="auth-title">Welcome back</h1>
          <p class="auth-lede">Write a Draft in German or French, then use step-by-step feedback to revise your own Errors.</p>
          <label class="auth-field">
            <span>Email or username</span>
            <input id="signinIdentifier" class="auth-input" name="username" autocomplete="username" autocapitalize="off" spellcheck="false" required>
          </label>
          <div class="auth-field">
            <label for="signinPassword">Password</label>
            <div class="password-wrap">
              <input id="signinPassword" class="auth-input" type="password" name="password" autocomplete="current-password" required>
              <button type="button" class="password-toggle" onclick="togglePasswordVisibility('signinPassword', this)" aria-pressed="false" aria-controls="signinPassword" aria-label="Show password">Show</button>
            </div>
          </div>
          <button type="submit" class="auth-primary">Sign in</button>
          <div class="auth-row">
            <button type="button" class="auth-link" onclick="showAuth('forgot')">Forgot password?</button>
          </div>
          <p id="inviteHint" class="auth-footnote"></p>
        </form>

        <form data-panel="register" class="auth-panel" onsubmit="submitRegister(event)">
          <h1 class="auth-title">Create your account</h1>
          <p class="auth-lede">You've been invited to Satzwerk. Use the email address your invite was sent to.</p>
          <label class="auth-field">
            <span>Email</span>
            <input id="registerEmail" class="auth-input" type="email" name="email" autocomplete="email" autocapitalize="off" spellcheck="false" required>
          </label>
          <label class="auth-field">
            <span>Username</span>
            <input id="registerUsername" class="auth-input" name="username" autocomplete="username" autocapitalize="off" spellcheck="false" minlength="3" maxlength="50" required>
          </label>
          <div class="auth-field">
            <label for="registerPassword">Password</label>
            <div class="password-wrap">
              <input id="registerPassword" class="auth-input" type="password" name="new-password" autocomplete="new-password" minlength="8" maxlength="72" required>
              <button type="button" class="password-toggle" onclick="togglePasswordVisibility('registerPassword', this)" aria-pressed="false" aria-controls="registerPassword" aria-label="Show password">Show</button>
            </div>
            <p class="auth-hint">At least 8 characters.</p>
          </div>
          <button type="submit" class="auth-primary">Create account</button>
          <div class="auth-row">
            <span>Already have an account?</span>
            <button type="button" class="auth-link" onclick="showAuth('signin')">Sign in</button>
          </div>
        </form>

        <form data-panel="verify" class="auth-panel" onsubmit="submitVerify(event)">
          <h1 class="auth-title">Check your email</h1>
          <p class="auth-lede">We sent a 6-digit code to <strong id="verifyTarget" class="font-medium text-notebook-ink"></strong>. It's valid for 15 minutes.</p>
          <label class="auth-field">
            <span>Verification code</span>
            <input id="verifyCode" class="auth-input code-input" name="code" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{6}" maxlength="6" placeholder="······" required>
          </label>
          <button type="submit" class="auth-primary">Verify and continue</button>
          <div class="auth-row">
            <button id="resendBtn" type="button" class="auth-link" onclick="resendCode()">Send a new code</button>
            <span aria-hidden="true">·</span>
            <button type="button" class="auth-link" onclick="showAuth('signin')">Back to sign in</button>
          </div>
        </form>

        <form data-panel="forgot" class="auth-panel" onsubmit="submitForgot(event)">
          <h1 class="auth-title">Reset your password</h1>
          <p class="auth-lede">Enter your email or username, and we'll email you a link to choose a new password.</p>
          <label class="auth-field">
            <span>Email or username</span>
            <input id="forgotIdentifier" class="auth-input" name="username" autocomplete="username" autocapitalize="off" spellcheck="false" required>
          </label>
          <button type="submit" class="auth-primary">Send reset link</button>
          <div class="auth-row">
            <button type="button" class="auth-link" onclick="showAuth('signin')">Back to sign in</button>
          </div>
        </form>
      </div>
    </div>
  </main>

  <div id="studioView" class="hidden">
  <div id="studioAnnouncer" class="sr-only" role="status" aria-live="polite" aria-atomic="true"></div>
  <header class="studio-header mx-auto px-4 flex items-center justify-between gap-2.5">
    <div class="flex items-center min-w-0">
      <h1 class="brand-name"><span class="brand-mark">S</span>atzwerk</h1>
    </div>

    <div class="header-account flex items-center gap-2 ml-auto">
    <div id="levelPicker" class="level-picker" onkeydown="handleLevelPopoverKeydown(event)">
      <button
        id="levelMenuBtn"
        type="button"
        onclick="toggleLevelMenu()"
        aria-expanded="false"
        aria-controls="levelPopover"
        aria-label="Writing language and level: German, B1"
        class="level-menu-btn"
      >
        <span id="levelMenuLangFull" class="lang-full">German</span>
        <span id="levelMenuLangShort" class="lang-short" aria-hidden="true">DE</span>
        <span class="level-menu-sep" aria-hidden="true">&middot;</span>
        <span id="levelMenuCefr" class="level-menu-cefr">B1</span>
        <svg class="menu-chevron" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M3 4.5L6 7.5L9 4.5"></path>
        </svg>
      </button>

      <div
        id="levelPopover"
        role="region"
        aria-label="Writing language and level"
        class="level-popover hidden"
      >
        <div class="space-y-3">
          <div class="space-y-1.5">
            <span class="level-label">Language</span>
            <div class="segment-track" role="group" aria-label="Writing language">
              <button type="button" onclick="selectLanguage('de')" data-lang="de" aria-pressed="true" class="lang-btn is-selected flex-1">German</button>
              <button type="button" onclick="selectLanguage('fr')" data-lang="fr" aria-pressed="false" class="lang-btn flex-1">French</button>
            </div>
            <select id="languageSelect" onchange="selectLanguage(this.value)" class="sr-only" aria-hidden="true" tabindex="-1">
              <option value="de" selected>de</option>
              <option value="fr">fr</option>
            </select>
          </div>

          <div class="space-y-1.5">
            <span class="level-label">CEFR level</span>
            <div class="segment-track" role="group" aria-label="Choose your writing level">
              <button type="button" onclick="selectCefr('A1')" data-cefr="A1" aria-pressed="false" class="cefr-btn flex-1">A1</button>
              <button type="button" onclick="selectCefr('A2')" data-cefr="A2" aria-pressed="false" class="cefr-btn flex-1">A2</button>
              <button type="button" onclick="selectCefr('B1')" data-cefr="B1" aria-pressed="true" class="cefr-btn is-selected flex-1">B1</button>
              <button type="button" onclick="selectCefr('B2')" data-cefr="B2" aria-pressed="false" class="cefr-btn flex-1">B2</button>
            </div>
            <select id="cefrSelect" onchange="selectCefr(this.value)" class="sr-only" aria-hidden="true" tabindex="-1">
              <option value="A1">A1</option>
              <option value="A2">A2</option>
              <option value="B1" selected>B1</option>
              <option value="B2">B2</option>
            </select>
          </div>

          <p id="levelStatus" class="level-help" aria-live="polite">Level B1 &middot; feedback &amp; new Writing Tasks</p>
        </div>
      </div>
    </div>

    <div id="streakPicker" class="streak-picker hidden" onkeydown="handleStreakPopoverKeydown(event)">
    <button
      id="streakBadge"
      type="button"
      onclick="toggleStreakPopover()"
      aria-expanded="false"
      aria-controls="streakPopover"
      class="streak-badge hidden"
    >
      <span id="streakText" class="sr-only"></span>
      <span id="streakWeeks" aria-hidden="true"></span>
      <span id="streakDots" class="streak-dots" aria-hidden="true"></span>
    </button>

    <div
      id="streakPopover"
      role="region"
      aria-label="Weekly Streak"
      class="streak-popover hidden"
    >
      <div class="space-y-2">
        <div class="flex items-center justify-between gap-3">
          <span id="streakPopoverTitle" class="text-sm font-medium text-notebook-ink"></span>
          <span id="streakPopoverDots" class="streak-dots" aria-hidden="true"></span>
        </div>
        <p id="streakPopoverProgress" class="text-xs font-medium text-bark-ink"></p>
        <p class="pt-2 border-t border-rule-line text-xs text-lichen-grey leading-relaxed">3 Practice days in a Monday–Sunday week build your Streak. Submitting a Revision or completing a Draft counts as a Practice day.</p>
      </div>
    </div>
    </div>

    <button
      id="themeToggleBtn"
      type="button"
      onclick="toggleTheme()"
      aria-pressed="false"
      aria-label="Switch to dark mode"
      title="Switch to dark mode"
      class="theme-toggle-btn"
    >
      <svg class="icon-moon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
      </svg>
      <svg class="icon-sun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <circle cx="12" cy="12" r="4"></circle>
        <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path>
      </svg>
    </button>

    <div id="accountPicker" class="account-picker" onkeydown="handleLedgerDrawerKeydown(event)">
    <button
      id="accountBtn"
      type="button"
      onclick="toggleLedgerDrawer()"
      aria-expanded="false"
      aria-controls="ledgerDrawer"
      title="Your account and Error Ledger"
      class="account-btn"
    >
      <span id="accountInitial" class="account-avatar" aria-hidden="true"></span>
      <span id="accountName" class="account-name">Account</span>
    </button>

    <div
      id="ledgerDrawer"
      role="region"
      aria-label="Account and Error Ledger"
      class="ledger-drawer hidden"
    >
      <div class="ledger-account-row">
        <div class="min-w-0">
          <div class="ledger-section-label">Signed in as</div>
          <div id="drawerName" class="text-sm font-medium text-notebook-ink truncate"></div>
          <div id="drawerEmail" class="text-xs text-lichen-grey truncate"></div>
        </div>
        <button type="button" onclick="signOut()" class="quiet-btn shrink-0">Log out</button>
      </div>
      <div class="ledger-body">
        <div class="ledger-head">
          <div class="flex items-baseline justify-between gap-2 flex-wrap">
            <span class="ledger-title">Error Ledger &middot; <span id="ledgerLangName">German</span></span>
            <span id="ledgerWindowMeta" class="ledger-window-meta hidden"></span>
          </div>
          <p class="text-xs text-lichen-grey leading-relaxed">Recent First submissions and revealed Corrections shape your next Writing Task.</p>
        </div>
        <div class="space-y-1.5">
          <span class="ledger-section-label">Active Weaknesses</span>
          <div id="ledgerBadges" class="ledger-list"></div>
        </div>
        <div id="ledgerStabilizing" class="ledger-stabilizing hidden">
          <span class="ledger-section-label">Stabilizing &middot; Ready for check-in</span>
          <div id="ledgerStabilizingBadges" class="ledger-list"></div>
        </div>
      </div>
    </div>
    </div>
    </div>
  </header>

  <main class="studio-main mx-auto px-4 pb-16 space-y-4">

    <div class="writing-sheet">

      <div class="sheet-header flex items-center justify-between gap-2.5 flex-wrap">
        <div class="flex items-baseline gap-2 flex-wrap min-w-0">
          <h2 class="sheet-band-title">Writing Task</h2>
        </div>
        <div class="task-controls flex items-center gap-2 flex-wrap ml-auto">
        <span class="text-type-wrap">
          <select id="textTypeSelect" class="text-type-select" aria-label="Text type" onchange="selectTextType(this.value)">
            <option value="any">Any type</option>
            <option value="message">Message</option>
            <option value="personal_email">Personal email</option>
            <option value="formal_email">Formal email</option>
            <option value="story">Story</option>
            <option value="opinion">Opinion</option>
            <option value="complaint">Complaint</option>
          </select>
          <svg class="menu-chevron" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M3 4.5L6 7.5L9 4.5"></path>
          </svg>
        </span>
        <div class="length-switch" role="group" aria-label="Task length">
          <button type="button" data-length="short" onclick="selectTaskLength('short')" title="About 30 words" aria-label="Short, about 30 words">Short</button>
          <button type="button" data-length="medium" onclick="selectTaskLength('medium')" title="About 60 words" aria-label="Medium, about 60 words">Medium</button>
          <button type="button" data-length="long" onclick="selectTaskLength('long')" title="About 120 words" aria-label="Long, about 120 words">Long</button>
        </div>
        <button
          id="promptBtn"
          type="button"
          onclick="generatePrompt()"
          class="inline-flex items-center gap-1.5"
        >
          <svg id="promptSpinner" class="hidden animate-spin w-3 h-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="9" stroke-opacity="0.25"></circle>
            <path d="M21 12a9 9 0 0 1-9 9"></path>
          </svg>
          <span id="promptBtnText">New Writing Task</span>
        </button>
        </div>
      </div>

      <div id="promptBox" class="sheet-task hidden space-y-3">
        <p id="taskError" class="hidden notice-error px-3.5 py-2.5 text-sm"></p>
        <div id="taskToolbar" class="task-toolbar hidden">
          <span class="inline-flex items-center gap-2 flex-wrap min-w-0">
            <span id="taskSummaryMeta" class="task-summary-meta"></span>
            <span id="taskExamTag" class="exam-tag hidden"></span>
          </span>
          <div class="task-tool-actions">
            <button
              id="taskDismissBtn"
              type="button"
              onclick="dismissWritingTask()"
              class="task-tool-btn"
            >
              Clear task
            </button>
          </div>
        </div>

        <div id="taskBody" class="space-y-3">
          <p id="promptText" class="text-sm text-notebook-ink leading-relaxed"></p>
          <div id="taskRequirements" class="hidden space-y-1.5">
            <div class="task-section-label">Requirements · self-check as you write</div>
            <ul id="taskRequirementList" class="space-y-1.5"></ul>
          </div>
          <div id="taskWordBank" class="hidden space-y-1.5">
            <button id="wordBankToggle" type="button" class="word-bank-toggle" aria-expanded="false" aria-controls="taskWordBankList" onclick="toggleWordBank()">
              <span id="wordBankToggleLabel">Word bank</span>
              <svg class="menu-chevron" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M3 4.5L6 7.5L9 4.5"></path>
              </svg>
            </button>
            <div id="taskWordBankList" class="word-bank hidden"></div>
          </div>
        </div>

        <p id="promptLevelNote" class="hidden text-xs text-hint-amber-ink"></p>
      </div>

      <div id="revisionBanner" class="revision-banner hidden px-5 py-2.5 flex items-center justify-between gap-3 text-xs">
        <span>
          <strong class="font-medium">Revision:</strong> Revise your Draft using the Cards below, then select Check Revision.
        </span>
        <button
          type="button"
          onclick="confirmStartOver()"
          class="banner-link text-xs shrink-0"
        >
          Start over
        </button>
      </div>

      <div id="sheetEditor" class="sheet-editor">
        <div id="draftSpotlight" class="draft-spotlight hidden" role="region" aria-label="Highlighted sentence in Draft">
          <div class="draft-spotlight-head">
            <span id="draftSpotlightLabel" class="card-sentence"></span>
            <div class="draft-spotlight-actions">
              <button id="spotlightEditBtn" type="button" onclick="editHighlightedQuote()" class="card-tool">Edit in Draft</button>
              <button id="spotlightCloseBtn" type="button" onclick="clearDraftSpotlight()" class="card-tool" aria-label="Hide sentence highlight">Hide</button>
            </div>
          </div>
          <p id="draftSpotlightBody" class="draft-spotlight-body"></p>
        </div>

        <textarea
          id="draftInput"
          rows="4"
          lang="de"
          spellcheck="false"
          autocapitalize="off"
          oninput="onDraftInput()"
          onkeydown="handleEditorKeydown(event)"
          class="w-full bg-transparent focus:outline-none resize-y"
          placeholder="Write your Draft in German…"
        ></textarea>
        <p id="emptyStateGuide" class="empty-state-guide">Generate a targeted Writing Task above, or write freely here.</p>
      </div>

      <div id="editorTools" class="editor-tools" role="toolbar" aria-label="Writing tools">
        <div id="diacriticStrip" class="diacritic-strip" role="group" aria-label="Special characters">
          <button
            id="diacriticShiftBtn"
            type="button"
            onmousedown="event.preventDefault()"
            onclick="toggleDiacriticShift()"
            aria-pressed="false"
            aria-label="Uppercase special characters"
            title="Toggle uppercase"
            class="editor-tool-key editor-tool-shift"
          >&#8679;</button>
          <div id="diacriticKeys" class="diacritic-keys"></div>
        </div>
        <button
          id="hypothesisBtn"
          type="button"
          onmousedown="event.preventDefault()"
          onclick="wrapHypothesisSelection()"
          aria-label="Wrap selection in ?…? to test a Hypothesis"
          title="Wrap selected phrase or word in ?…? to test a Hypothesis"
          class="editor-tool-key editor-tool-hypothesis"
        >
          <span>?…?</span>
          <span class="hypothesis-btn-label">Hypothesis</span>
        </button>
      </div>

      <div id="confirmedBanner" class="confirmed-banner hidden mx-5 mb-4"></div>

      <div class="sheet-footer">
        <div class="footer-bar flex items-center justify-between flex-wrap gap-3">
          <p id="editorHint" class="editor-hint">
            Wrap uncertain words in <code class="syntax-chip">?…?</code> to test a Hypothesis<span class="shortcut-hint"> · ⌘/Ctrl+Enter checks</span>.
          </p>

          <div class="draft-actions flex items-center gap-2 ml-auto">
            <div id="examplesWrap" class="draft-examples" onkeydown="handleExamplesKeydown(event)">
              <button
                id="examplesToggleBtn"
                type="button"
                onclick="toggleExamples()"
                aria-expanded="false"
                aria-controls="examplesTray"
                class="example-trigger"
              >
                <span>Try an example</span>
                <svg class="menu-chevron" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M3 4.5L6 7.5L9 4.5"></path>
                </svg>
              </button>
            </div>
            <span id="wordCounter" class="word-counter hidden" aria-live="polite"></span>
            <span id="attemptBadge" class="attempt-badge hidden"></span>
            <button
              id="analyzeBtn"
              type="button"
              onclick="analyzeDraft()"
              aria-keyshortcuts="Control+Enter Meta+Enter"
              class="font-medium transition inline-flex items-center gap-2"
            >
              <svg id="btnSpinner" class="hidden animate-spin w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="9" stroke-opacity="0.25"></circle>
                <path d="M21 12a9 9 0 0 1-9 9"></path>
              </svg>
              <span id="btnText">Check Writing</span>
            </button>
          </div>
        </div>

        <div
          id="examplesTray"
          class="examples-shelf hidden"
          role="group"
          aria-label="Example Drafts"
          onkeydown="handleExamplesKeydown(event)"
        >
          <button type="button" onclick="setExample(1)" class="example-card">
            <span class="example-card-head">
              <span class="example-card-title">Draft with Errors</span>
              <span class="example-card-arrow" aria-hidden="true">&rarr;</span>
            </span>
            <span class="example-card-desc">Opens Cards on the 5-rung feedback ladder</span>
            <span id="examplePreview1" class="example-card-preview"></span>
          </button>
          <button type="button" onclick="setExample(2)" class="example-card">
            <span class="example-card-head">
              <span class="example-card-title">Confirmed ?Hypothesis?</span>
              <span class="example-card-arrow" aria-hidden="true">&rarr;</span>
            </span>
            <span class="example-card-desc">Tests an uncertain phrase wrapped in ?…?</span>
            <span id="examplePreview2" class="example-card-preview"></span>
          </button>
          <button type="button" onclick="setExample(3)" class="example-card">
            <span class="example-card-head">
              <span class="example-card-title">No Errors</span>
              <span class="example-card-arrow" aria-hidden="true">&rarr;</span>
            </span>
            <span class="example-card-desc">Completes on First submission</span>
            <span id="examplePreview3" class="example-card-preview"></span>
          </button>
        </div>
      </div>
    </div>

    <div id="statusIndicator" class="hidden text-center py-2 font-mono text-xs text-lichen-grey animate-pulse">
      <span id="statusText">Checking your Draft…</span>
    </div>

    <div id="noticeBanner" class="notice hidden"></div>

    <div id="resultsSection" class="hidden space-y-3">
      <div class="space-y-1 px-0.5 pt-2">
        <div class="flex items-center justify-between gap-3">
          <h2 class="task-section-label">Feedback</h2>
          <span id="cardCount" class="font-mono text-xs text-lichen-grey"></span>
        </div>
        <p class="text-xs text-lichen-grey">Open one step at a time as needed. Revising an Error without showing its Correction earns a Repair.</p>
      </div>
      <div id="cardsContainer" class="space-y-3"></div>
    </div>

  </main>
  </div>

  <div id="confirmModal" class="confirm-backdrop hidden" onclick="handleConfirmBackdrop(event)">
    <div
      class="confirm-dialog"
      role="alertdialog"
      aria-modal="true"
      aria-labelledby="confirmTitle"
      aria-describedby="confirmMessage"
      onkeydown="handleConfirmKeydown(event)"
    >
      <h2 id="confirmTitle" class="confirm-title"></h2>
      <p id="confirmMessage" class="confirm-body"></p>
      <div class="confirm-actions">
        <button id="confirmCancelBtn" type="button" onclick="resolveConfirm(false)" class="quiet-btn">Keep writing</button>
        <button id="confirmAcceptBtn" type="button" onclick="resolveConfirm(true)" class="confirm-primary">Discard</button>
      </div>
    </div>
  </div>

  <script>
    const TAXONOMY_DESCRIPTIONS = {
      "WO-V2": { name: "Verb-Second Word Order", cefr: "A1", summary: "The conjugated verb must be the second element in a main clause." },
      "WO-SEP": { name: "Separable Verb", cefr: "A1", summary: "The separable prefix moves to the end of the clause." },
      "WO-VF": { name: "Subordinate Clause Word Order", cefr: "A2", summary: "The conjugated verb goes to the very end after words like weil, dass, or wenn." },
      "WO-KLAM": { name: "Sentence Bracket", cefr: "A1", summary: "Participles and infinitives go to the end of the clause." },
      "WO-TMP": { name: "Time–Manner–Place Order", cefr: "B1", summary: "Order expressions as: Time before Manner before Place." },
      "KAS-AKK": { name: "Accusative Case", cefr: "A1", summary: "Direct objects take the accusative case." },
      "KAS-DAT": { name: "Dative Case", cefr: "A2", summary: "Indirect objects and dative verbs (like helfen or danken) take dative." },
      "KAS-GEN": { name: "Genitive Case", cefr: "B2", summary: "Used for possession and after prepositions like wegen, trotz, während." },
      "KAS-PREP": { name: "Preposition Case", cefr: "A2", summary: "mit/zu/aus/bei/nach/von require Dative; für/ohne/gegen require Accusative." },
      "KAS-2WEG": { name: "Two-Way Preposition", cefr: "A2", summary: "Use accusative for movement/direction and dative for static location." },
      "ADJ-END": { name: "Adjective Ending", cefr: "B1", summary: "Adjective ending must match the article, gender, and case." },
      "ART-GEN": { name: "Noun Gender & Article", cefr: "A1", summary: "The article must match the grammatical gender of the noun." },
      "N-PL": { name: "Plural Form", cefr: "A1", summary: "Check the plural ending of the noun." },
      "PRO-REL": { name: "Relative Pronoun", cefr: "B1", summary: "Matches the gender/number of the noun it refers to, and case from its role." },
      "PRO-KAS": { name: "Pronoun Case", cefr: "A2", summary: "Check personal pronoun case (e.g., mir vs. mich, ihm vs. ihn)." },
      "V-KONJ": { name: "Verb Conjugation", cefr: "A1", summary: "Verb ending or stem must match the subject." },
      "V-TEMP": { name: "Tense & Auxiliary", cefr: "A2", summary: "Check past auxiliary (haben vs. sein) or tense choice." },
      "V-PART": { name: "Past Participle", cefr: "A2", summary: "Check Partizip II spelling (ge- prefix and -t/-en ending)." },
      "V-K2": { name: "Konjunktiv II", cefr: "B1", summary: "Used for hypothetical or polite statements (würde, hätte, wäre, könnte)." },
      "V-REFL": { name: "Reflexive Pronoun", cefr: "A2", summary: "Missing or incorrect reflexive pronoun (mich/dich/sich)." },
      "PREP-W": { name: "Preposition Choice", cefr: "B1", summary: "Check which preposition pairs with this verb or expression." },
      "ORTH": { name: "Spelling & Capitalization", cefr: "A1", summary: "Check noun capitalization, umlauts, or ß/ss." },
      "WORTW": { name: "Word Choice", cefr: "B2", summary: "This word isn't German, or another word sounds more natural." },
      "SONST": { name: "General Grammar", cefr: "B2", summary: "General sentence structure issue." },

      "FR-GEN": { name: "Noun Gender & Article", cefr: "A1", summary: "The article (le/la, un/une, ce/cette) must match the noun's gender." },
      "FR-PL": { name: "Written Plural", cefr: "A1", summary: "Plural nouns take a silent -s or -x, and the article must match the noun's number." },
      "FR-ADJ": { name: "Adjective Agreement & Position", cefr: "A1", summary: "Adjectives agree in gender/number and usually follow the noun (except BAGS)." },
      "FR-ART": { name: "Partitive & Article Choice", cefr: "A2", summary: "Use du/de la/des for unspecified quantities, or 'de' after negation." },
      "FR-CONJ": { name: "Verb Conjugation", cefr: "A1", summary: "Verb ending must match the subject." },
      "FR-AUX": { name: "Auxiliary (être vs. avoir)", cefr: "A2", summary: "Motion verbs (aller, venir, partir...) and reflexive verbs use être in the past." },
      "FR-PP": { name: "Past Participle Agreement", cefr: "B1", summary: "Check participle ending (-é/-i/-u) and agreement with être or preceding object." },
      "FR-IMP": { name: "Passé Composé vs. Imparfait", cefr: "A2", summary: "Use passé composé for completed actions and imparfait for ongoing background." },
      "FR-SUBJ": { name: "Subjunctive Mood", cefr: "B1", summary: "Use the subjunctive after expressions of necessity, emotion, doubt, or bien que." },
      "FR-COND": { name: "Conditional & Si-Clauses", cefr: "B1", summary: "Use imparfait after 'si' and conditional in the result clause." },
      "FR-REFL": { name: "Reflexive Verb", cefr: "A2", summary: "Missing or incorrect reflexive pronoun (me/te/se/nous/vous)." },
      "FR-CLIT": { name: "Object Pronoun Order", cefr: "B1", summary: "Check pronoun choice (le/la/lui/leur/y/en) and place it before the verb." },
      "FR-NEG": { name: "Negation Placement", cefr: "A1", summary: "Place ne ... pas around the conjugated verb or auxiliary." },
      "FR-REL": { name: "Relative Pronoun (qui/que/dont/où)", cefr: "B1", summary: "Use qui for subject, que for direct object, dont for 'de', où for place/time." },
      "FR-PREP": { name: "Prepositions & Contractions", cefr: "A1", summary: "Contract à+le → au, à+les → aux, de+le → du, de+les → des." },
      "FR-INF": { name: "Verb + Infinitive Preposition", cefr: "B1", summary: "Check whether the verb takes à, de, or nothing before an infinitive." },
      "FR-CEST": { name: "C'est vs. Il/Elle est", cefr: "A2", summary: "Use c'est before an article + noun, or an adjective about a situation (c'est génial). Use il/elle est before a bare profession, or an adjective describing a specific person or thing." },
      "FR-ORTH": { name: "Spelling, Accents & Elision", cefr: "A1", summary: "Misspelled or missing letters, accents (é/è/ê/ç), and elision before a vowel (j'/l'/qu'/n')." },
      "FR-LEX": { name: "Word Choice", cefr: "B2", summary: "This word isn't French, or another phrasing is more natural." },
      "FR-AUTRE": { name: "General Grammar", cefr: "B2", summary: "General French sentence structure issue." }
    };

    const EXAMPLES = {
      de: {
        1: "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit.",
        2: "Ich helfe ?dem Mann?, weil ich heute Zeit habe.",
        3: "Gestern bin ich mit meiner Schwester ins Kino gegangen."
      },
      fr: {
        1: "Hier je ?ai allé? ?à le? cinéma avec mes amis.",
        2: "Je parle ?au professeur? parce que j'ai une question.",
        3: "Hier soir, je suis allé au théâtre avec ma sœur."
      }
    };

    const DIACRITICS = {
      de: {
        lower: ['ä', 'ö', 'ü', 'ß'],
        upper: ['Ä', 'Ö', 'Ü', 'ß']
      },
      fr: {
        lower: ['é', 'è', 'ê', 'ë', 'à', 'â', 'ç', 'œ', 'ù', 'û', 'ô', 'î', 'ï'],
        upper: ['É', 'È', 'Ê', 'Ë', 'À', 'Â', 'Ç', 'Œ', 'Ù', 'Û', 'Ô', 'Î', 'Ï']
      }
    };

    let attemptNumber = 1;
    let firstErrorCount = null;
    let diacriticShift = false;
    let analyzing = false;
    let analyzeController = null;
    let draftEpoch = 0;
    const revealing = new Set();
    let isRevision = false;
    let draftId = null;
    let submittedText = '';
    let draftCompleted = false;
    let currentConfirmedHypotheses = [];
    let writingTask = null;
    let currentLanguage = 'de';
    let currentCefr = 'B1';
    let storageAvailable = true;
    const TASK_LENGTH_KEY = 'satzwerk.taskLength';
    const TASK_LENGTH_WORDS = { short: 30, medium: 60, long: 120 };
    let taskLength = 'short';
    const TEXT_TYPE_KEY = 'satzwerk.textType';
    const TEXT_TYPE_NAMES = {
      message: 'Message',
      personal_email: 'Personal email',
      formal_email: 'Formal email',
      story: 'Story',
      opinion: 'Opinion',
      complaint: 'Complaint'
    };
    let textType = 'any';

    const SESSION_KEY = 'satzwerk.session';
    const INVITE_KEY = 'satzwerk.invite';
    const STUDIO_KEY_PREFIX = 'satzwerk.studio.';
    const LAST_USER_ID_KEY = 'satzwerk.lastUserId';
    const THEME_KEY = 'satzwerk.theme';

    let session = loadSession();
    let account = null;
    let lastUserId = null;
    let restoredUserId = null;
    let pendingSignIn = null;
    let inviteToken = takeInviteFromUrl();
    let refreshing = null;
    let confirmPending = null;
    let confirmOpener = null;
    let highlightedQuoteRange = null;

    function mediaMatches(query) {
      return Boolean(typeof window !== 'undefined' && window.matchMedia && window.matchMedia(query).matches);
    }

    function isCoarsePointer() {
      return mediaMatches('(pointer: coarse)');
    }

    function prefersReducedMotion() {
      return mediaMatches('(prefers-reduced-motion: reduce)');
    }

    function autoResizeDraftInput() {
      const input = document.getElementById('draftInput');
      if (!input) return;
      if (!mediaMatches('(max-width: 640px), (pointer: coarse)')) {
        input.style.height = '';
        return;
      }
      input.style.height = 'auto';
      const nextHeight = Math.max(142, input.scrollHeight);
      input.style.height = `${nextHeight}px`;
    }

    function scrollResultIntoView(el) {
      if (!el || !el.getBoundingClientRect || !el.scrollIntoView) return;
      if (!mediaMatches('(max-width: 640px), (pointer: coarse)')) return;
      const rect = el.getBoundingClientRect();
      if (rect.top > window.innerHeight * 0.65) {
        el.scrollIntoView({
          behavior: prefersReducedMotion() ? 'auto' : 'smooth',
          block: 'start'
        });
      }
    }

    function getSentenceSpans(text) {
      const source = String(text || '');
      if (!source.trim()) return [];
      const masked = source.replace(
        /(\s|^)(\?(?=[^\s.!?])[^.!?\n]*?\S\?)/g,
        (_, pre, marker) => pre + '_'.repeat(marker.length)
      );
      const bounds = [0];
      const boundaryRe = /[.!?]\s+/g;
      let match;
      while ((match = boundaryRe.exec(masked)) !== null) {
        bounds.push(match.index + match[0].length);
      }
      bounds.push(source.length);
      const sentences = [];
      for (let i = 0; i < bounds.length - 1; i += 1) {
        let start = bounds[i];
        let end = bounds[i + 1];
        while (start < end && /\s/.test(source[start])) start += 1;
        while (end > start && /\s/.test(source[end - 1])) end -= 1;
        if (start < end) {
          sentences.push({ start, end, text: source.slice(start, end) });
        }
      }
      return sentences;
    }

    function countWords(text) {
      return text.split(/\s+/).filter(token => /[\p{L}\p{N}]/u.test(token)).length;
    }

    function updateWordCounter() {
      const counter = document.getElementById('wordCounter');
      if (!counter) return;
      const input = document.getElementById('draftInput');
      const count = countWords(input ? input.value : '');
      if (count === 0) {
        counter.textContent = '';
        counter.classList.add('hidden');
        return;
      }
      const noun = count === 1 ? 'word' : 'words';
      const target = writingTask ? TASK_LENGTH_WORDS[writingTask.task_length] : null;
      counter.textContent = target
        ? `${count} ${noun} · aim for about ${target}${count >= target ? ' ✓' : ''}`
        : `${count} ${noun}`;
      counter.classList.remove('hidden');
    }

    class SessionExpired extends Error {}

    function loadSession() {
      try {
        const stored = JSON.parse(localStorage.getItem(SESSION_KEY) || 'null');
        return stored && stored.access && stored.refresh ? stored : null;
      } catch { return null; }
    }

    function saveSession(next) {
      session = next;
      try {
        if (next) localStorage.setItem(SESSION_KEY, JSON.stringify(next));
        else localStorage.removeItem(SESSION_KEY);
      } catch { }
    }

    function takeInviteFromUrl() {
      const params = new URLSearchParams(location.search);
      const fromUrl = params.get('invite');
      if (fromUrl) {
        params.delete('invite');
        const query = params.toString();
        history.replaceState(null, '', location.pathname + (query ? `?${query}` : '') + location.hash);
        try { sessionStorage.setItem(INVITE_KEY, fromUrl); } catch {}
        return fromUrl;
      }
      try { return sessionStorage.getItem(INVITE_KEY); } catch { return null; }
    }

    function forgetInvite() {
      inviteToken = null;
      try { sessionStorage.removeItem(INVITE_KEY); } catch {}
    }

    async function readJson(res) {
      try { return await res.json(); } catch { return {}; }
    }

    function errorMessage(data, fallback) {
      if (data && data.message) return data.message;
      if (data && typeof data.detail === 'string') return data.detail;
      if (data && Array.isArray(data.detail) && data.detail.length) {
        return data.detail.map(d => d.msg).join(' ');
      }
      return fallback;
    }

    function refreshSession() {
      if (!session) return Promise.resolve(false);
      if (!refreshing) {
        const refreshToken = session.refresh;
        refreshing = (async () => {
          try {
            const res = await fetch('/auth/refresh', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ refresh_token: refreshToken })
            });
            if (!res.ok) return false;
            const data = await res.json();
            saveSession({ access: data.access_token, refresh: data.refresh_token });
            return true;
          } finally {
            refreshing = null;
          }
        })();
      }
      return refreshing;
    }

    const LLM_TIMEOUT_MS = 120000;
    const REQUEST_TIMEOUT_MS = 30000;
    const NETWORK_MESSAGE = "Couldn't reach Satzwerk. Check your connection and try again.";
    const TIMEOUT_MESSAGE = 'This is taking longer than usual. Your text is still here, so try again in a moment.';
    const SERVER_MESSAGE = 'Something went wrong on our side. Your text is still here, so try again in a moment.';
    const BUSY_MESSAGE = 'Too many requests in a short time. Wait a minute, then try again.';

    function friendlyError(err) {
      if (err instanceof TypeError) return NETWORK_MESSAGE;
      if (err && err.name === 'TimeoutError') return TIMEOUT_MESSAGE;
      return (err && err.message) || SERVER_MESSAGE;
    }

    function statusMessage(status, data, fallback) {
      if (status === 429) return BUSY_MESSAGE;
      if (status >= 500) return SERVER_MESSAGE;
      return errorMessage(data, fallback);
    }

    async function api(path, { method = 'GET', body, timeout, signal } = {}) {
      const send = async () => {
        const headers = { 'Content-Type': 'application/json' };
        if (session) headers['Authorization'] = `Bearer ${session.access}`;
        const controller = (timeout || signal) ? new AbortController() : null;
        let timedOutByTimer = false;
        const onAbort = () => controller.abort();
        if (signal && controller) {
          if (signal.aborted) controller.abort();
          else signal.addEventListener('abort', onAbort, { once: true });
        }
        const timer = (timeout && controller)
          ? setTimeout(() => { timedOutByTimer = true; controller.abort(); }, timeout)
          : null;
        try {
          return await fetch(path, {
            method,
            headers,
            body: body === undefined ? undefined : JSON.stringify(body),
            signal: controller ? controller.signal : undefined
          });
        } catch (err) {
          if (timedOutByTimer) {
            const timedOut = new Error(TIMEOUT_MESSAGE);
            timedOut.name = 'TimeoutError';
            throw timedOut;
          }
          throw err;
        } finally {
          if (timer) clearTimeout(timer);
          if (signal && controller) signal.removeEventListener('abort', onAbort);
        }
      };
      let res = await send();
      if (res.status === 401) {
        if (await refreshSession()) res = await send();
        if (res.status === 401) {
          endSession('Your session has expired. Sign in again to carry on.');
          throw new SessionExpired();
        }
      }
      return res;
    }

    async function publicPost(path, body) {
      const res = await fetch(path, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      return { ok: res.ok, status: res.status, data: await readJson(res) };
    }

    function showView(name) {
      document.getElementById('authView').classList.toggle('hidden', name !== 'auth');
      document.getElementById('studioView').classList.toggle('hidden', name !== 'studio');
      if (name === 'studio') autoResizeDraftInput();
    }

    function setAuthMessage(text, kind = 'error') {
      const el = document.getElementById('authMessage');
      if (!text) {
        el.classList.add('hidden');
        el.textContent = '';
        return;
      }
      el.className = `auth-message ${kind}`;
      el.setAttribute('role', kind === 'error' ? 'alert' : 'status');
      el.textContent = text;
    }

    function togglePasswordVisibility(inputId, btn) {
      const input = document.getElementById(inputId);
      if (!input || !btn) return;
      const show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      btn.textContent = show ? 'Hide' : 'Show';
      btn.setAttribute('aria-pressed', String(show));
      btn.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
    }

    function resetPasswordVisibility() {
      document.querySelectorAll('.password-toggle').forEach(btn => {
        const inputId = btn.getAttribute('aria-controls');
        const input = inputId ? document.getElementById(inputId) : null;
        if (input) input.type = 'password';
        btn.textContent = 'Show';
        btn.setAttribute('aria-pressed', 'false');
        btn.setAttribute('aria-label', 'Show password');
      });
    }

    function showAuth(panel, message = null, kind = 'info') {
      if (panel === 'register' && !inviteToken) panel = 'signin';
      resetPasswordVisibility();
      showView('auth');
      document.querySelectorAll('.auth-panel').forEach(form => {
        form.classList.toggle('hidden', form.dataset.panel !== panel);
      });
      setAuthMessage(message, kind);
      document.getElementById('inviteHint').innerHTML = inviteToken
        ? `Have an invite? <button type="button" class="auth-link" onclick="showAuth('register')">Create your account</button>`
        : 'Satzwerk is invite-only for now. To create an account, open the link in your invite.';
      if (panel === 'verify') document.getElementById('verifyCode').focus();
      window.scrollTo(0, 0);
    }

    async function withBusy(form, busyLabel, work) {
      const button = form.querySelector('button[type="submit"]');
      const label = button.textContent;
      button.disabled = true;
      button.textContent = busyLabel;
      setAuthMessage(null);
      try {
        await work();
      } catch (err) {
        setAuthMessage(err instanceof TypeError
          ? "Couldn't reach Satzwerk. Check your connection and try again."
          : (err.message || 'Something went wrong. Please try again.'));
      } finally {
        button.disabled = false;
        button.textContent = label;
      }
    }

    async function signIn(identifier, password) {
      const { ok, status, data } = await publicPost('/auth/login', { identifier, password });
      if (ok) {
        pendingSignIn = null;
        document.querySelectorAll('.auth-panel').forEach(form => form.reset());
        resetPasswordVisibility();
        saveSession({ access: data.access_token, refresh: data.refresh_token });
        await startStudio();
        return;
      }
      if (status === 403) {
        pendingSignIn = { identifier, password };
        showVerify(identifier, "Your email address isn't verified yet. Enter the code we sent you, or send a new one.");
        return;
      }
      throw new Error(errorMessage(data, "We couldn't sign you in. Please try again."));
    }

    function submitSignIn(event) {
      event.preventDefault();
      const identifier = document.getElementById('signinIdentifier').value.trim();
      const password = document.getElementById('signinPassword').value;
      return withBusy(event.target, 'Signing in…', () => signIn(identifier, password));
    }

    function submitRegister(event) {
      event.preventDefault();
      const email = document.getElementById('registerEmail').value.trim();
      const username = document.getElementById('registerUsername').value.trim();
      const password = document.getElementById('registerPassword').value;
      return withBusy(event.target, 'Creating your account…', async () => {
        const { ok, data } = await publicPost('/auth/register', {
          email, username, password, invite_token: inviteToken
        });
        if (!ok) throw new Error(errorMessage(data, "We couldn't create your account."));
        forgetInvite();
        pendingSignIn = { identifier: email, password };
        showVerify(email);
      });
    }

    function showVerify(identifier, message = null) {
      document.getElementById('verifyTarget').textContent = identifier.includes('@') ? identifier : 'your email address';
      document.getElementById('verifyCode').value = '';
      showAuth('verify', message);
    }

    function submitVerify(event) {
      event.preventDefault();
      const code = document.getElementById('verifyCode').value.trim();
      return withBusy(event.target, 'Checking…', async () => {
        if (!pendingSignIn) {
          showAuth('signin', 'Sign in to finish verifying your email address.');
          return;
        }
        const { ok, data } = await publicPost('/auth/verify-code', { identifier: pendingSignIn.identifier, code });
        if (!ok) throw new Error(errorMessage(data, "That code didn't work. Please try again."));
        await signIn(pendingSignIn.identifier, pendingSignIn.password);
      });
    }

    async function resendCode() {
      const button = document.getElementById('resendBtn');
      if (!pendingSignIn) return showAuth('signin');
      button.disabled = true;
      try {
        const { ok, data } = await publicPost('/auth/resend-code', { identifier: pendingSignIn.identifier });
        setAuthMessage(
          ok ? 'A new code is on its way. Check your inbox.' : errorMessage(data, "We couldn't send a new code."),
          ok ? 'success' : 'error'
        );
      } catch {
        setAuthMessage("Couldn't reach Satzwerk. Check your connection and try again.");
      } finally {
        button.disabled = false;
      }
    }

    function submitForgot(event) {
      event.preventDefault();
      const identifier = document.getElementById('forgotIdentifier').value.trim();
      return withBusy(event.target, 'Sending…', async () => {
        const { ok, data } = await publicPost('/auth/forgot-password', { identifier });
        if (!ok) throw new Error(errorMessage(data, "We couldn't send a reset link."));
        showAuth('signin', 'If an account matches, a reset link is on its way. It works for 15 minutes.', 'success');
      });
    }

    function askConfirm({ title, message, confirmLabel, cancelLabel = 'Keep writing' }) {
      if (confirmPending) {
        const prev = confirmPending;
        confirmPending = null;
        prev(false);
      }
      confirmOpener = document.activeElement instanceof HTMLElement ? document.activeElement : null;
      document.getElementById('confirmTitle').textContent = title;
      document.getElementById('confirmMessage').textContent = message;
      const cancelBtn = document.getElementById('confirmCancelBtn');
      const acceptBtn = document.getElementById('confirmAcceptBtn');
      cancelBtn.textContent = cancelLabel;
      acceptBtn.textContent = confirmLabel;
      document.getElementById('confirmModal').classList.remove('hidden');
      cancelBtn.focus();
      return new Promise(resolve => {
        confirmPending = resolve;
      });
    }

    function resolveConfirm(accepted) {
      const modal = document.getElementById('confirmModal');
      if (modal.classList.contains('hidden') && !confirmPending) return;
      modal.classList.add('hidden');
      const resolve = confirmPending;
      confirmPending = null;
      const opener = confirmOpener;
      confirmOpener = null;
      if (opener && opener.isConnected) opener.focus();
      if (resolve) resolve(Boolean(accepted));
    }

    function handleConfirmBackdrop(event) {
      if (event.target === event.currentTarget) resolveConfirm(false);
    }

    function handleConfirmKeydown(event) {
      if (event.key === 'Escape') {
        event.preventDefault();
        resolveConfirm(false);
        return;
      }
      if (event.key === 'Tab') {
        const cancelBtn = document.getElementById('confirmCancelBtn');
        const acceptBtn = document.getElementById('confirmAcceptBtn');
        if (event.shiftKey && document.activeElement === cancelBtn) {
          event.preventDefault();
          acceptBtn.focus();
        } else if (!event.shiftKey && document.activeElement === acceptBtn) {
          event.preventDefault();
          cancelBtn.focus();
        }
      }
    }

    function studioStorageKey(userId) {
      return userId ? `${STUDIO_KEY_PREFIX}${userId}` : null;
    }

    function loadLastUserId() {
      try {
        const raw = localStorage.getItem(LAST_USER_ID_KEY);
        const parsed = raw ? Number(raw) : NaN;
        return Number.isInteger(parsed) && parsed > 0 ? parsed : null;
      } catch { return null; }
    }

    function saveLastUserId(userId) {
      try {
        if (userId) localStorage.setItem(LAST_USER_ID_KEY, String(userId));
        else localStorage.removeItem(LAST_USER_ID_KEY);
      } catch {}
    }

    function loadStudioState(userId) {
      const key = studioStorageKey(userId);
      if (!key) return null;
      try {
        const parsed = JSON.parse(localStorage.getItem(key) || 'null');
        return parsed && typeof parsed === 'object' ? parsed : null;
      } catch { return null; }
    }

    function saveStudioState() {
      const targetUserId = (account && account.id) || restoredUserId;
      const key = studioStorageKey(targetUserId);
      if (!key) return;
      const rawText = document.getElementById('draftInput').value;
      const payload = {
        v: 1,
        language: currentLanguage,
        cefrLevel: currentCefr,
        draftText: draftCompleted ? '' : rawText,
        writingTask: writingTask ? {
          id: writingTask.id,
          language: writingTask.language,
          cefr_level: writingTask.cefr_level,
          task_length: writingTask.task_length || null,
          text_type: writingTask.text_type || null,
          exam_task: writingTask.exam_task || null,
          scenario: writingTask.scenario,
          requirements: writingTask.requirements || [],
          word_bank: writingTask.word_bank || [],
          checkedRequirements: Array.isArray(writingTask.checkedRequirements) ? writingTask.checkedRequirements : [],
          wordBankOpen: Boolean(writingTask.wordBankOpen)
        } : null,
        revision: isRevision && draftId !== null ? {
          draftId,
          attemptNumber,
          firstErrorCount,
          submittedText,
          cards: window._lastCards || [],
          confirmedHypotheses: currentConfirmedHypotheses
        } : null
      };
      try {
        localStorage.setItem(key, JSON.stringify(payload));
        storageAvailable = true;
      } catch {
        storageAvailable = false;
      }
    }

    function clearSavedDraftForUser(userId) {
      const key = studioStorageKey(userId);
      if (!key) return;
      try {
        localStorage.setItem(key, JSON.stringify({
          v: 1,
          language: currentLanguage,
          cefrLevel: currentCefr,
          draftText: '',
          writingTask: null,
          revision: null
        }));
      } catch {}
    }

    function hasUnsentDraft() {
      return Boolean(document.getElementById('draftInput').value.trim()) && !draftCompleted;
    }

    function hasActiveWork() {
      return isRevision || hasUnsentDraft();
    }

    function setExamplesOpen(open) {
      const tray = document.getElementById('examplesTray');
      const btn = document.getElementById('examplesToggleBtn');
      tray.classList.toggle('hidden', !open);
      btn.setAttribute('aria-expanded', String(Boolean(open)));
    }

    function toggleExamples() {
      const tray = document.getElementById('examplesTray');
      const nextOpen = tray.classList.contains('hidden');
      setExamplesOpen(nextOpen);
      if (nextOpen) {
        const firstChip = tray.querySelector('button');
        if (firstChip) firstChip.focus();
      }
    }

    function handleExamplesKeydown(event) {
      if (event.key === 'Escape' && !document.getElementById('examplesTray').classList.contains('hidden')) {
        event.preventDefault();
        setExamplesOpen(false);
        document.getElementById('examplesToggleBtn').focus();
      }
    }

    function updateEmptyStateGuide() {
      const guide = document.getElementById('emptyStateGuide');
      if (!guide) return;
      const input = document.getElementById('draftInput');
      const promptBox = document.getElementById('promptBox');
      const hasTaskBox = promptBox && !promptBox.classList.contains('hidden');
      const show = !writingTask && !hasTaskBox && !isRevision && !(input && input.value.trim());
      guide.classList.toggle('hidden', !show);
    }

    function updateExamplesVisibility() {
      const isEmpty = !document.getElementById('draftInput').value.trim() && !isRevision;
      const wrap = document.getElementById('examplesWrap');
      if (!isEmpty) setExamplesOpen(false);
      wrap.classList.toggle('hidden', !isEmpty);
      updateEmptyStateGuide();
    }

    function onDraftInput() {
      draftCompleted = false;
      clearDraftSpotlight();
      clearCardLocateNotes();
      updateExamplesVisibility();
      updateWordCounter();
      autoResizeDraftInput();
      syncCardEditedStates();
      saveStudioState();
    }

    if (typeof window !== 'undefined' && window.addEventListener) {
      window.addEventListener('resize', autoResizeDraftInput);
    }

    window.addEventListener('beforeunload', event => {
      if (!storageAvailable && hasActiveWork()) {
        event.preventDefault();
        event.returnValue = '';
      }
    });

    async function startStudio() {
      const cachedUserId = loadLastUserId();
      if (cachedUserId && restoredUserId !== cachedUserId) {
        restoreStudioForUser(cachedUserId);
      } else if (!restoredUserId) {
        updateExamplesVisibility();
      }
      if (cachedUserId) showView('studio');
      try {
        const res = await api('/auth/me');
        const data = await readJson(res);
        if (!res.ok) throw new Error(errorMessage(data, "Couldn't load your account."));
        account = data;
        saveLastUserId(data.id);
        if (lastUserId !== data.id && restoredUserId !== data.id) {
          restoreStudioForUser(data.id);
        }
        lastUserId = data.id;
        restoredUserId = data.id;
        showView('studio');
        saveStudioState();
        renderAccount();
        fetchWeaknesses();
        fetchStreak();
      } catch (err) {
        if (err instanceof SessionExpired) return;
        if (!cachedUserId) throw err;
        document.getElementById('ledgerBadges').innerHTML = `<span class="inline-error">${escapeHtml(err.message)}</span>`;
      }
    }

    async function fetchStreak() {
      try {
        const res = await api('/ai/streak');
        renderStreak(res.ok ? await readJson(res) : null);
      } catch (err) {
        if (!(err instanceof SessionExpired)) renderStreak(null);
      }
    }

    function renderStreak(streak) {
      const picker = document.getElementById('streakPicker');
      const badge = document.getElementById('streakBadge');
      if (picker) picker.classList.toggle('hidden', !streak);
      badge.classList.toggle('hidden', !streak);
      if (!streak) {
        setStreakPopoverOpen(false);
        return;
      }
      const weeks = streak.streak_weeks;
      const days = streak.practice_days_this_week;
      const needed = streak.days_needed;
      const titleText = weeks === 0 ? 'No Streak yet' : `${weeks}-week Streak`;
      const progressText = `${days} of ${needed} Practice ${needed === 1 ? 'day' : 'days'} this week`;
      const label = `${titleText}. ${progressText}.`;
      badge.title = label;
      document.getElementById('streakText').textContent = label;
      document.getElementById('streakWeeks').textContent = `${weeks} wk`;
      const titleEl = document.getElementById('streakPopoverTitle');
      const progressEl = document.getElementById('streakPopoverProgress');
      if (titleEl) titleEl.textContent = titleText;
      if (progressEl) progressEl.textContent = progressText;
      const makeDots = () => Array.from({ length: needed }, (_, i) => {
        const dot = document.createElement('span');
        dot.className = i < days ? 'streak-dot is-on' : 'streak-dot';
        return dot;
      });
      document.getElementById('streakDots').replaceChildren(...makeDots());
      const popoverDots = document.getElementById('streakPopoverDots');
      if (popoverDots) popoverDots.replaceChildren(...makeDots());
    }

    function renderAccount() {
      const name = account ? account.username : '';
      document.getElementById('accountInitial').textContent = Array.from(name)[0] || '';
      document.getElementById('accountName').textContent = name || 'Account';
      document.getElementById('drawerName').textContent = name;
      document.getElementById('drawerEmail').textContent = account ? account.email : '';
    }

    function clearStudioDOM() {
      applyLanguageUI('de');
      applyCefrUI('B1');
      setLevelMenuOpen(false);
      setStreakPopoverOpen(false);
      setDrawerOpen(false);
      clearWritingTask();
      const windowMeta = document.getElementById('ledgerWindowMeta');
      if (windowMeta) {
        windowMeta.textContent = '';
        windowMeta.classList.add('hidden');
      }
      document.getElementById('ledgerBadges').innerHTML = '';
      document.getElementById('ledgerStabilizingBadges').innerHTML = '';
      document.getElementById('ledgerStabilizing').classList.add('hidden');
      document.getElementById('draftInput').value = '';
      draftCompleted = false;
      setExamplesOpen(false);
      resetDraftAttempt();
      updateExamplesVisibility();
      updateWordCounter();
      autoResizeDraftInput();
    }

    function restoreStudioForUser(userId) {
      const saved = loadStudioState(userId);
      const lang = saved && (saved.language === 'de' || saved.language === 'fr') ? saved.language : 'de';
      const level = saved && ['A1', 'A2', 'B1', 'B2'].includes(saved.cefrLevel) ? saved.cefrLevel : 'B1';
      const text = saved && typeof saved.draftText === 'string' ? saved.draftText : '';
      const rawTask = saved && saved.writingTask;
      const validTask = rawTask
        && typeof rawTask.id === 'number'
        && rawTask.language === lang
        && ['A1', 'A2', 'B1', 'B2'].includes(rawTask.cefr_level)
        && typeof rawTask.scenario === 'string'
        ? {
            id: rawTask.id,
            language: rawTask.language,
            cefr_level: rawTask.cefr_level,
            task_length: ['short', 'medium', 'long'].includes(rawTask.task_length) ? rawTask.task_length : null,
            text_type: TEXT_TYPE_NAMES[rawTask.text_type] ? rawTask.text_type : null,
            exam_task: typeof rawTask.exam_task === 'string' ? rawTask.exam_task : null,
            scenario: rawTask.scenario,
            requirements: Array.isArray(rawTask.requirements) ? rawTask.requirements : [],
            word_bank: Array.isArray(rawTask.word_bank) ? rawTask.word_bank : [],
            checkedRequirements: Array.isArray(rawTask.checkedRequirements)
              ? rawTask.checkedRequirements.map(Boolean)
              : [],
            wordBankOpen: rawTask.wordBankOpen === true
          }
        : null;
      const rawRev = saved && saved.revision;
      const validRev = rawRev
        && typeof rawRev.draftId === 'number'
        && typeof rawRev.attemptNumber === 'number'
        && rawRev.attemptNumber >= 2
        && Array.isArray(rawRev.cards)
        && rawRev.cards.length > 0
        ? rawRev
        : null;

      applyLanguageUI(lang);
      applyCefrUI(level);
      setLevelMenuOpen(false);
      setStreakPopoverOpen(false);
      writingTask = validTask;
      renderWritingTask(writingTask);
      document.getElementById('draftInput').value = text;
      draftCompleted = false;
      setExamplesOpen(false);
      document.getElementById('noticeBanner').classList.add('hidden');

      if (validRev) {
        if (analyzeController) {
          analyzeController.abort();
          analyzeController = null;
        }
        draftEpoch += 1;
        draftId = validRev.draftId;
        attemptNumber = validRev.attemptNumber;
        firstErrorCount = typeof validRev.firstErrorCount === 'number' && validRev.firstErrorCount >= 0
          ? validRev.firstErrorCount
          : validRev.cards.length;
        submittedText = typeof validRev.submittedText === 'string' ? validRev.submittedText : '';
        isRevision = true;
        updateAttemptUI();
        const confirmed = Array.isArray(validRev.confirmedHypotheses) ? validRev.confirmedHypotheses : [];
        renderConfirmedHypotheses(confirmed, lang);
        renderCards(validRev.cards, lang);
      } else {
        resetDraftAttempt();
      }
      updateExamplesVisibility();
      updateWordCounter();
      autoResizeDraftInput();
      restoredUserId = userId;
    }

    function endSession(message) {
      resolveConfirm(false);
      saveSession(null);
      saveLastUserId(null);
      account = null;
      renderAccount();
      renderStreak(null);
      setLevelMenuOpen(false);
      setStreakPopoverOpen(false);
      setDrawerOpen(false);
      showAuth('signin', message);
    }

    async function signOut() {
      if (hasActiveWork()) {
        const ok = await askConfirm({
          title: 'Log out?',
          message: isRevision
            ? 'Logging out clears your current Draft and Revision progress from this browser.'
            : 'Logging out clears your unsent Draft from this browser.',
          confirmLabel: 'Log out',
          cancelLabel: isRevision ? 'Keep revising' : 'Keep writing'
        });
        if (!ok) return;
      }
      const userIdToClear = (account && account.id) || lastUserId || restoredUserId;
      clearSavedDraftForUser(userIdToClear);
      saveLastUserId(null);
      clearStudioDOM();
      lastUserId = null;
      restoredUserId = null;
      endSession(null);
    }

    function resolveTheme() {
      let saved = null;
      try { saved = localStorage.getItem(THEME_KEY); } catch (_) {}
      if (saved === 'dark' || saved === 'light') return saved;
      return mediaMatches('(prefers-color-scheme: dark)') ? 'dark' : 'light';
    }

    function applyTheme(theme, persist = false) {
      const next = theme === 'dark' ? 'dark' : 'light';
      document.documentElement.dataset.theme = next;
      if (persist) {
        try { localStorage.setItem(THEME_KEY, next); } catch (_) {}
      }
      const isDark = next === 'dark';
      const label = isDark ? 'Switch to light mode' : 'Switch to dark mode';
      ['themeToggleBtn', 'authThemeToggleBtn'].forEach(id => {
        const btn = document.getElementById(id);
        if (!btn) return;
        btn.setAttribute('aria-pressed', String(isDark));
        btn.setAttribute('aria-label', label);
        btn.title = label;
      });
    }

    function toggleTheme() {
      const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      applyTheme(next, true);
      announce(next === 'dark' ? 'Dark mode enabled.' : 'Light mode enabled.');
    }

    if (typeof window !== 'undefined' && window.matchMedia) {
      const darkSchemeMedia = window.matchMedia('(prefers-color-scheme: dark)');
      const onSchemeChange = event => {
        let saved = null;
        try { saved = localStorage.getItem(THEME_KEY); } catch (_) {}
        if (saved !== 'dark' && saved !== 'light') {
          applyTheme(event.matches ? 'dark' : 'light', false);
        }
      };
      if (darkSchemeMedia.addEventListener) darkSchemeMedia.addEventListener('change', onSchemeChange);
      else if (darkSchemeMedia.addListener) darkSchemeMedia.addListener(onSchemeChange);
    }

    window.addEventListener('storage', event => {
      if (event.key === THEME_KEY) {
        applyTheme(resolveTheme(), false);
        return;
      }
      if (event.key !== SESSION_KEY) return;
      const next = loadSession();
      if (!next && session) {
        session = null;
        clearStudioDOM();
        lastUserId = null;
        restoredUserId = null;
        endSession('You signed out in another tab.');
      } else if (next && !session) {
        session = next;
        startStudio();
      } else {
        session = next;
      }
    });

    function escapeHtml(str) {
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    }

    function updateLevelMenuSummary() {
      const langName = currentLanguage === 'fr' ? 'French' : 'German';
      const langShort = currentLanguage === 'fr' ? 'FR' : 'DE';
      const fullEl = document.getElementById('levelMenuLangFull');
      const shortEl = document.getElementById('levelMenuLangShort');
      const cefrEl = document.getElementById('levelMenuCefr');
      const btn = document.getElementById('levelMenuBtn');
      if (fullEl) fullEl.textContent = langName;
      if (shortEl) shortEl.textContent = langShort;
      if (cefrEl) cefrEl.textContent = currentCefr;
      if (btn) btn.setAttribute('aria-label', `Writing language and level: ${langName}, ${currentCefr}`);
    }

    function setLevelMenuOpen(open) {
      const popover = document.getElementById('levelPopover');
      const btn = document.getElementById('levelMenuBtn');
      if (!popover || !btn) return;
      popover.classList.toggle('hidden', !open);
      btn.setAttribute('aria-expanded', String(Boolean(open)));
    }

    function setStreakPopoverOpen(open) {
      const popover = document.getElementById('streakPopover');
      const btn = document.getElementById('streakBadge');
      if (!popover || !btn) return;
      popover.classList.toggle('hidden', !open);
      btn.setAttribute('aria-expanded', String(Boolean(open)));
    }

    function toggleLevelMenu() {
      const popover = document.getElementById('levelPopover');
      if (!popover) return;
      const nextOpen = popover.classList.contains('hidden');
      if (nextOpen) {
        setStreakPopoverOpen(false);
        setDrawerOpen(false);
      }
      setLevelMenuOpen(nextOpen);
    }

    function toggleStreakPopover() {
      const popover = document.getElementById('streakPopover');
      if (!popover) return;
      const nextOpen = popover.classList.contains('hidden');
      if (nextOpen) {
        setLevelMenuOpen(false);
        setDrawerOpen(false);
      }
      setStreakPopoverOpen(nextOpen);
    }

    function handleLevelPopoverKeydown(event) {
      const popover = document.getElementById('levelPopover');
      if (event.key === 'Escape' && popover && !popover.classList.contains('hidden')) {
        event.preventDefault();
        setLevelMenuOpen(false);
        const btn = document.getElementById('levelMenuBtn');
        if (btn) btn.focus();
      }
    }

    function handleStreakPopoverKeydown(event) {
      const popover = document.getElementById('streakPopover');
      if (event.key === 'Escape' && popover && !popover.classList.contains('hidden')) {
        event.preventDefault();
        setStreakPopoverOpen(false);
        const btn = document.getElementById('streakBadge');
        if (btn) btn.focus();
      }
    }

    function handleLedgerDrawerKeydown(event) {
      const drawer = document.getElementById('ledgerDrawer');
      if (event.key === 'Escape' && drawer && !drawer.classList.contains('hidden')) {
        event.preventDefault();
        setDrawerOpen(false);
        const btn = document.getElementById('accountBtn');
        if (btn) btn.focus();
      }
    }

    if (typeof document !== 'undefined' && document.addEventListener) {
      document.addEventListener('click', event => {
        const modal = document.getElementById('confirmModal');
        if (modal && !modal.classList.contains('hidden')) return;
        const levelPopover = document.getElementById('levelPopover');
        const levelPicker = document.getElementById('levelPicker');
        if (levelPopover && !levelPopover.classList.contains('hidden') && levelPicker && levelPicker.contains && event.target && !levelPicker.contains(event.target)) {
          setLevelMenuOpen(false);
        }
        const streakPopover = document.getElementById('streakPopover');
        const streakPicker = document.getElementById('streakPicker');
        if (streakPopover && !streakPopover.classList.contains('hidden') && streakPicker && streakPicker.contains && event.target && !streakPicker.contains(event.target)) {
          setStreakPopoverOpen(false);
        }
        const ledgerDrawer = document.getElementById('ledgerDrawer');
        const accountPicker = document.getElementById('accountPicker');
        if (ledgerDrawer && !ledgerDrawer.classList.contains('hidden') && accountPicker && accountPicker.contains && event.target && !accountPicker.contains(event.target)) {
          setDrawerOpen(false);
        }
      });
    }

    function renderExamplePreviews(lang) {
      const validLang = lang === 'fr' ? 'fr' : 'de';
      const set = EXAMPLES[validLang] || EXAMPLES.de;
      [1, 2, 3].forEach(num => {
        const el = document.getElementById(`examplePreview${num}`);
        if (el) {
          el.lang = validLang;
          el.textContent = `“${set[num]}”`;
        }
      });
    }

    function applyLanguageUI(lang) {
      const validLang = lang === 'fr' ? 'fr' : 'de';
      const langName = validLang === 'fr' ? 'French' : 'German';
      currentLanguage = validLang;
      document.getElementById('languageSelect').value = validLang;
      const draftInput = document.getElementById('draftInput');
      draftInput.lang = validLang;
      draftInput.placeholder = `Write your Draft in ${langName}…`;
      const ledgerLangName = document.getElementById('ledgerLangName');
      if (ledgerLangName) ledgerLangName.textContent = langName;
      document.querySelectorAll('.lang-btn').forEach(btn => {
        const selected = btn.getAttribute('data-lang') === validLang;
        btn.classList.toggle('is-selected', selected);
        btn.setAttribute('aria-pressed', String(selected));
      });
      renderExamplePreviews(validLang);
      renderDiacriticKeys(validLang);
      updateLevelMenuSummary();
    }

    function renderDiacriticKeys(lang) {
      const container = document.getElementById('diacriticKeys');
      const shiftBtn = document.getElementById('diacriticShiftBtn');
      if (!container) return;
      const validLang = lang === 'fr' ? 'fr' : 'de';
      const set = DIACRITICS[validLang] || DIACRITICS.de;
      const chars = diacriticShift ? set.upper : set.lower;
      if (shiftBtn) shiftBtn.setAttribute('aria-pressed', String(diacriticShift));
      container.replaceChildren(...chars.map(ch => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'editor-tool-key';
        btn.lang = validLang;
        btn.textContent = ch;
        btn.setAttribute('aria-label', `Insert ${ch}`);
        btn.addEventListener('mousedown', event => event.preventDefault());
        btn.addEventListener('click', () => insertDiacritic(ch));
        return btn;
      }));
    }

    function toggleDiacriticShift() {
      diacriticShift = !diacriticShift;
      renderDiacriticKeys(currentLanguage);
    }

    function insertIntoDraft(text, caretOffset = text.length, replaceStart = null, replaceEnd = null) {
      const textarea = document.getElementById('draftInput');
      if (!textarea) return;
      const start = replaceStart !== null ? replaceStart : (typeof textarea.selectionStart === 'number' ? textarea.selectionStart : textarea.value.length);
      const end = replaceEnd !== null ? replaceEnd : (typeof textarea.selectionEnd === 'number' ? textarea.selectionEnd : start);
      const nextCaret = start + caretOffset;
      if (typeof textarea.setRangeText === 'function') {
        textarea.setRangeText(text, start, end, 'end');
      } else {
        textarea.value = textarea.value.slice(0, start) + text + textarea.value.slice(end);
      }
      try { textarea.focus({ preventScroll: true }); } catch { textarea.focus(); }
      textarea.setSelectionRange(nextCaret, nextCaret);
      onDraftInput();
    }

    function insertDiacritic(ch) {
      insertIntoDraft(ch);
      if (diacriticShift) {
        diacriticShift = false;
        renderDiacriticKeys(currentLanguage);
      }
    }

    function wrapHypothesisSelection() {
      const textarea = document.getElementById('draftInput');
      if (!textarea) return;
      const value = textarea.value;
      const start = typeof textarea.selectionStart === 'number' ? textarea.selectionStart : value.length;
      const end = typeof textarea.selectionEnd === 'number' ? textarea.selectionEnd : start;

      if (start < end) {
        const selected = value.slice(start, end);
        const leadingMatch = selected.match(/^\s*/);
        const trailingMatch = selected.match(/\s*$/);
        const leading = leadingMatch ? leadingMatch[0] : '';
        const trailing = trailingMatch ? trailingMatch[0] : '';
        const core = selected.slice(leading.length, selected.length - trailing.length);
        if (!core) {
          insertIntoDraft('??', 1, start, end);
          return;
        }
        const unwrapped = core.length > 2 && core.startsWith('?') && core.endsWith('?')
          ? core.slice(1, -1)
          : `?${core}?`;
        const replacement = leading + unwrapped + trailing;
        insertIntoDraft(replacement, leading.length + unwrapped.length, start, end);
        return;
      }

      const wordChar = /[^\s.!?,;:()"„“«»]/;
      let wordStart = start;
      let wordEnd = start;
      while (wordStart > 0 && wordChar.test(value[wordStart - 1])) wordStart -= 1;
      while (wordEnd < value.length && wordChar.test(value[wordEnd])) wordEnd += 1;
      if (wordStart < wordEnd) {
        const word = value.slice(wordStart, wordEnd);
        const nextWord = word.length > 2 && word.startsWith('?') && word.endsWith('?')
          ? word.slice(1, -1)
          : `?${word}?`;
        insertIntoDraft(nextWord, nextWord.length, wordStart, wordEnd);
        return;
      }

      insertIntoDraft('??', 1, start, end);
    }

    async function selectLanguage(lang) {
      const targetLang = lang === 'fr' ? 'fr' : 'de';
      if (targetLang === currentLanguage) {
        document.getElementById('languageSelect').value = currentLanguage;
        return;
      }
      document.getElementById('languageSelect').value = currentLanguage;
      const hasTaskToLose = Boolean(writingTask) && !draftCompleted;
      if (hasActiveWork() || hasTaskToLose) {
        const popover = document.getElementById('levelPopover');
        const menuBtn = document.getElementById('levelMenuBtn');
        if (popover && !popover.classList.contains('hidden')) {
          setLevelMenuOpen(false);
          if (menuBtn) menuBtn.focus();
        }
        const langName = targetLang === 'fr' ? 'French' : 'German';
        const message = isRevision
          ? 'Switching languages clears your current Draft, Revision progress, and Cards.'
          : (hasUnsentDraft() && writingTask
            ? 'Switching languages clears your current Draft and Writing Task.'
            : (hasUnsentDraft()
              ? 'Switching languages clears your current Draft.'
              : 'Switching languages clears your current Writing Task.'));
        const ok = await askConfirm({
          title: `Switch to ${langName}?`,
          message,
          confirmLabel: `Switch to ${langName}`,
          cancelLabel: isRevision ? 'Keep revising' : 'Keep writing'
        });
        if (!ok) return;
      }
      applyLanguageUI(targetLang);
      document.getElementById('draftInput').value = '';
      draftCompleted = false;
      setExamplesOpen(false);
      clearWritingTask();
      resetDraftAttempt();
      updateExamplesVisibility();
      updateWordCounter();
      autoResizeDraftInput();
      saveStudioState();
      if (account) fetchWeaknesses();
    }

    function updatePromptLevelNote() {
      const promptNote = document.getElementById('promptLevelNote');
      if (writingTask && writingTask.cefr_level !== currentCefr && !document.getElementById('promptBox').classList.contains('hidden')) {
        promptNote.textContent = `This Writing Task was created for ${writingTask.cefr_level}, so a ${currentCefr} Draft won't count as answering it. Choose “New Writing Task” to get one for ${currentCefr}.`;
        promptNote.classList.remove('hidden');
      } else {
        promptNote.classList.add('hidden');
      }
    }

    function applyCefrUI(level) {
      const validLevel = ['A1', 'A2', 'B1', 'B2'].includes(level) ? level : 'B1';
      currentCefr = validLevel;
      document.getElementById('cefrSelect').value = validLevel;
      document.querySelectorAll('.cefr-btn').forEach(btn => {
        const selected = btn.getAttribute('data-cefr') === validLevel;
        btn.classList.toggle('is-selected', selected);
        btn.setAttribute('aria-pressed', String(selected));
      });
      document.getElementById('levelStatus').textContent = `Level ${validLevel} · feedback & new Writing Tasks`;
      updateLevelMenuSummary();
      updatePromptLevelNote();
    }

    function selectCefr(level) {
      if (!['A1', 'A2', 'B1', 'B2'].includes(level)) {
        document.getElementById('cefrSelect').value = currentCefr;
        return;
      }
      if (level === currentCefr) {
        document.getElementById('cefrSelect').value = currentCefr;
        return;
      }
      applyCefrUI(level);
      saveStudioState();
      if (account) fetchWeaknesses();
    }

    function setDrawerOpen(open) {
      if (open) {
        setLevelMenuOpen(false);
        setStreakPopoverOpen(false);
      }
      const expanded = String(Boolean(open));
      document.getElementById('ledgerDrawer').classList.toggle('hidden', !open);
      document.getElementById('accountBtn').setAttribute('aria-expanded', expanded);
    }

    function toggleLedgerDrawer() {
      setDrawerOpen(document.getElementById('ledgerDrawer').classList.contains('hidden'));
    }

    function handleEditorKeydown(e) {
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
        e.preventDefault();
        analyzeDraft();
      }
    }

    function updateAttemptUI() {
      const badge = document.getElementById('attemptBadge');
      const btnText = document.getElementById('btnText');
      const revBanner = document.getElementById('revisionBanner');

      if (isRevision) {
        badge.textContent = `Revision ${attemptNumber - 1}`;
        badge.classList.remove('hidden');
        btnText.textContent = "Check Revision";
        revBanner.classList.remove('hidden');
      } else {
        badge.classList.add('hidden');
        btnText.textContent = "Check Writing";
        revBanner.classList.add('hidden');
      }
    }

    function announce(message) {
      const region = document.getElementById('studioAnnouncer');
      region.textContent = '';
      setTimeout(() => { region.textContent = message; }, 50);
    }

    function showNotice(message, kind) {
      const notice = document.getElementById('noticeBanner');
      notice.className = `notice notice-${kind}`;
      notice.textContent = message;
      announce(message);
    }

    function resetDraftAttempt() {
      if (analyzeController) {
        analyzeController.abort();
        analyzeController = null;
      }
      draftEpoch += 1;
      analyzing = false;
      attemptNumber = 1;
      firstErrorCount = null;
      isRevision = false;
      draftId = null;
      submittedText = '';
      currentConfirmedHypotheses = [];
      window._lastCards = [];
      clearDraftSpotlight();
      document.getElementById('analyzeBtn').disabled = false;
      document.getElementById('btnSpinner').classList.add('hidden');
      document.getElementById('statusIndicator').classList.add('hidden');
      updateAttemptUI();
      const resultsSection = document.getElementById('resultsSection');
      resultsSection.classList.add('hidden');
      resultsSection.classList.remove('is-checking');
      resultsSection.removeAttribute('aria-busy');
      document.getElementById('cardsContainer').innerHTML = '';
      document.getElementById('noticeBanner').classList.add('hidden');
      const confirmedBanner = document.getElementById('confirmedBanner');
      confirmedBanner.classList.add('hidden');
      confirmedBanner.classList.remove('is-checking');
      confirmedBanner.innerHTML = '';
    }

    async function confirmStartOver() {
      if (hasActiveWork()) {
        const ok = await askConfirm({
          title: 'Start over?',
          message: 'Starting over clears your current Draft and Cards so you can begin a new Draft.',
          confirmLabel: 'Start over',
          cancelLabel: 'Keep revising'
        });
        if (!ok) return;
      }
      document.getElementById('draftInput').value = '';
      draftCompleted = false;
      setExamplesOpen(false);
      resetDraftAttempt();
      updateExamplesVisibility();
      updateWordCounter();
      autoResizeDraftInput();
      saveStudioState();
      document.getElementById('draftInput').focus();
    }

    function formatLedgerCue(item) {
      const cues = [];
      if (item.status === 'improving') cues.push('Improving');
      if (item.needed_rewrite) cues.push('Used Correction');
      if (!cues.length && item.drafts_affected > 1) {
        cues.push(`${item.drafts_affected} Drafts`);
      } else if (!cues.length && item.recent_errors > 0) {
        cues.push(`${item.recent_errors} ${item.recent_errors === 1 ? 'Error' : 'Errors'}`);
      }
      return cues.join(' · ');
    }

    async function fetchWeaknesses() {
      const lang = currentLanguage;
      const langName = lang === 'fr' ? 'French' : 'German';
      const ledgerBadges = document.getElementById('ledgerBadges');
      const stabilizingWrap = document.getElementById('ledgerStabilizing');
      const stabilizingBadges = document.getElementById('ledgerStabilizingBadges');
      const windowMeta = document.getElementById('ledgerWindowMeta');

      try {
        const res = await api(`/ai/ledger?language=${encodeURIComponent(lang)}`);
        const data = await readJson(res);
        if (!res.ok) throw new Error(errorMessage(data, "Couldn't load your Error Ledger."));
        if (lang !== currentLanguage) return;
        const focus = Array.isArray(data.focus) ? data.focus : [];
        const stabilizing = Array.isArray(data.stabilizing) ? data.stabilizing : [];
        const windowCount = typeof data.first_submissions_window === 'number' ? data.first_submissions_window : 0;
        if (windowMeta) {
          if (windowCount > 0) {
            windowMeta.textContent = `${windowCount} ${windowCount === 1 ? 'First submission' : 'First submissions'}`;
            windowMeta.classList.remove('hidden');
          } else {
            windowMeta.textContent = '';
            windowMeta.classList.add('hidden');
          }
        }

        if (!focus.length && !stabilizing.length) {
          ledgerBadges.innerHTML = `<p class="ledger-empty">No ${langName} Weaknesses yet. Submit a Draft to build your Error Ledger.</p>`;
          stabilizingBadges.innerHTML = '';
          stabilizingWrap.classList.add('hidden');
          return;
        }
        if (focus.length) {
          ledgerBadges.innerHTML = focus.map(item => {
            const meta = TAXONOMY_DESCRIPTIONS[item.pattern_code] || { name: item.pattern_code, cefr: '' };
            const cue = formatLedgerCue(item);
            const cefrHtml = meta.cefr ? `<span class="ledger-cefr">${escapeHtml(meta.cefr)}</span>` : '';
            const cueClass = item.needed_rewrite ? 'weakness-meta is-caution' : 'weakness-meta';
            const cueHtml = cue ? `<span class="${cueClass}">${escapeHtml(cue)}</span>` : '';
            return `<div class="weakness-badge"><span class="ledger-pattern">${escapeHtml(meta.name)}${cefrHtml}</span>${cueHtml}</div>`;
          }).join('');
        } else {
          ledgerBadges.innerHTML = `<p class="ledger-empty">No active ${langName} Weaknesses right now.</p>`;
        }
        if (stabilizing.length) {
          stabilizingBadges.innerHTML = stabilizing.map(item => {
            const meta = TAXONOMY_DESCRIPTIONS[item.pattern_code] || { name: item.pattern_code, cefr: '' };
            const cefrHtml = meta.cefr ? `<span class="ledger-cefr">${escapeHtml(meta.cefr)}</span>` : '';
            return `<div class="weakness-badge is-stabilizing"><span class="ledger-pattern">${escapeHtml(meta.name)}${cefrHtml}</span><span class="weakness-meta">Clean recently</span></div>`;
          }).join('');
          stabilizingWrap.classList.remove('hidden');
        } else {
          stabilizingBadges.innerHTML = '';
          stabilizingWrap.classList.add('hidden');
        }
      } catch (err) {
        if (err instanceof SessionExpired) return;
        if (windowMeta) {
          windowMeta.textContent = '';
          windowMeta.classList.add('hidden');
        }
        ledgerBadges.innerHTML = `<span class="inline-error">${escapeHtml(err.message)}</span>`;
        stabilizingBadges.innerHTML = '';
        stabilizingWrap.classList.add('hidden');
      }
    }

    function renderTaskSummaryMeta(task) {
      const metaEl = document.getElementById('taskSummaryMeta');
      const examEl = document.getElementById('taskExamTag');
      if (!metaEl) return;
      if (examEl) {
        examEl.textContent = task && task.exam_task ? `Like ${task.exam_task}` : '';
        examEl.classList.toggle('hidden', !(task && task.exam_task));
      }
      if (!task) {
        metaEl.textContent = '';
        return;
      }
      const reqs = Array.isArray(task.requirements) ? task.requirements : [];
      const checked = Array.isArray(task.checkedRequirements) ? task.checkedRequirements : [];
      const checkedCount = reqs.reduce((sum, _, idx) => sum + (checked[idx] ? 1 : 0), 0);
      const summaryParts = [];
      if (TEXT_TYPE_NAMES[task.text_type]) summaryParts.push(TEXT_TYPE_NAMES[task.text_type]);
      if (reqs.length) {
        summaryParts.push(checkedCount > 0
          ? `${checkedCount} of ${reqs.length} Requirements checked`
          : `${reqs.length} ${reqs.length === 1 ? 'Requirement' : 'Requirements'}`);
      }
      metaEl.textContent = summaryParts.join(' · ') || 'Active Writing Task';
    }

    function dismissWritingTask() {
      if (!writingTask) return;
      clearWritingTask();
      saveStudioState();
      announce('Writing Task cleared. Your Draft is still here.');
    }

    function renderWritingTask(task) {
      const promptBox = document.getElementById('promptBox');
      const promptText = document.getElementById('promptText');
      const toolbar = document.getElementById('taskToolbar');
      const taskBody = document.getElementById('taskBody');
      document.getElementById('taskError').classList.add('hidden');
      if (!task) {
        promptText.textContent = '';
        renderTaskDetails([], [], currentLanguage, []);
        setWordBankOpen(false);
        renderTaskSummaryMeta(null);
        if (toolbar) toolbar.classList.add('hidden');
        if (taskBody) taskBody.classList.add('hidden');
        document.getElementById('promptLevelNote').classList.add('hidden');
        promptBox.classList.add('hidden');
        updateWordCounter();
        updateEmptyStateGuide();
        return;
      }
      if (toolbar) toolbar.classList.remove('hidden');
      if (taskBody) taskBody.classList.remove('hidden');
      setEmphasisedText(promptText, task.scenario, task.language);
      renderTaskDetails(task.requirements || [], task.word_bank || [], task.language, task.checkedRequirements || []);
      setWordBankOpen(Boolean(task.wordBankOpen));
      renderTaskSummaryMeta(task);
      promptBox.classList.remove('hidden');
      updatePromptLevelNote();
      updateWordCounter();
      updateEmptyStateGuide();
    }

    async function generatePrompt() {
      if (analyzing) return;
      if (hasActiveWork()) {
        const ok = await askConfirm({
          title: 'New Writing Task?',
          message: isRevision
            ? 'Generating a new Writing Task clears your current Draft and Cards.'
            : 'Generating a new Writing Task clears your current Draft.',
          confirmLabel: 'New Writing Task',
          cancelLabel: isRevision ? 'Keep revising' : 'Keep writing'
        });
        if (!ok) return;
      }

      const btn = document.getElementById('promptBtn');
      const spinner = document.getElementById('promptSpinner');
      const btnText = document.getElementById('promptBtnText');
      const promptBox = document.getElementById('promptBox');
      const promptText = document.getElementById('promptText');
      const level = currentCefr;
      const lang = currentLanguage;
      const taskError = document.getElementById('taskError');

      btn.disabled = true;
      spinner.classList.remove('hidden');
      btnText.textContent = "Generating...";
      taskError.classList.add('hidden');
      announce('Generating a new Writing Task…');

      try {
        const res = await api('/ai/writing-tasks', {
          method: 'POST',
          body: { target_level: level, language: lang, length: taskLength, text_type: textType },
          timeout: LLM_TIMEOUT_MS
        });
        const data = await readJson(res);
        if (!res.ok) {
          throw new Error(res.status === 422
            ? "Satzwerk couldn't write a usable Writing Task just now. Try again in a moment."
            : statusMessage(res.status, data, SERVER_MESSAGE));
        }
        if (data.language !== currentLanguage) return;

        writingTask = {
          id: data.id,
          language: data.language,
          cefr_level: data.cefr_level,
          task_length: ['short', 'medium', 'long'].includes(data.task_length) ? data.task_length : taskLength,
          text_type: TEXT_TYPE_NAMES[data.text_type] ? data.text_type : null,
          exam_task: typeof data.exam_task === 'string' ? data.exam_task : null,
          scenario: data.scenario,
          requirements: data.requirements || [],
          word_bank: data.word_bank || [],
          checkedRequirements: []
        };
        renderWritingTask(writingTask);
        document.getElementById('draftInput').value = '';
        draftCompleted = false;
        setExamplesOpen(false);
        resetDraftAttempt();
        updateExamplesVisibility();
        updateWordCounter();
        autoResizeDraftInput();
        saveStudioState();
        announce(`New Writing Task: ${promptText.textContent}`);
      } catch (err) {
        if (err instanceof SessionExpired) return;
        if (!writingTask) {
          const toolbar = document.getElementById('taskToolbar');
          const taskBody = document.getElementById('taskBody');
          if (toolbar) toolbar.classList.add('hidden');
          if (taskBody) taskBody.classList.add('hidden');
        }
        taskError.textContent = friendlyError(err);
        taskError.classList.remove('hidden');
        promptBox.classList.remove('hidden');
        updateEmptyStateGuide();
        announce(taskError.textContent);
      } finally {
        btn.disabled = false;
        spinner.classList.add('hidden');
        btnText.textContent = "New Writing Task";
      }
    }

    function renderTaskDetails(requirements, wordBank, lang, checkedList = []) {
      const list = document.getElementById('taskRequirementList');
      list.replaceChildren(...requirements.map((req, idx) => {
        const item = document.createElement('li');
        const label = document.createElement('label');
        const isChecked = Boolean(checkedList[idx]);
        label.className = isChecked ? 'requirement requirement-checked' : 'requirement';
        const box = document.createElement('input');
        box.type = 'checkbox';
        box.className = 'requirement-check';
        box.checked = isChecked;
        box.addEventListener('change', () => {
          label.classList.toggle('requirement-checked', box.checked);
          if (writingTask) {
            if (!Array.isArray(writingTask.checkedRequirements)) writingTask.checkedRequirements = [];
            writingTask.checkedRequirements[idx] = box.checked;
            renderTaskSummaryMeta(writingTask);
            saveStudioState();
          }
        });
        const body = document.createElement('span');
        body.className = 'requirement-body';
        setEmphasisedText(body, req.text, lang);
        const pattern = document.createElement('span');
        pattern.className = 'requirement-pattern';
        pattern.textContent = (TAXONOMY_DESCRIPTIONS[req.pattern_code] || { name: req.pattern_code }).name;
        body.appendChild(pattern);
        label.append(box, body);
        item.appendChild(label);
        return item;
      }));
      document.getElementById('taskRequirements').classList.toggle('hidden', !requirements.length);

      const bank = document.getElementById('taskWordBankList');
      bank.replaceChildren(...wordBank.map(entry => {
        const cell = document.createElement('div');
        cell.className = 'word-bank-entry';
        const lemma = document.createElement('div');
        lemma.className = 'lemma';
        lemma.lang = lang || document.getElementById('languageSelect').value;
        lemma.textContent = entry.lemma;
        const gloss = document.createElement('div');
        gloss.className = 'gloss';
        gloss.textContent = entry.english;
        cell.append(lemma, gloss);
        return cell;
      }));
      document.getElementById('wordBankToggleLabel').textContent =
        `Word bank · ${wordBank.length} ${wordBank.length === 1 ? 'word' : 'words'}`;
      document.getElementById('taskWordBank').classList.toggle('hidden', !wordBank.length);
    }

    function setWordBankOpen(open) {
      document.getElementById('wordBankToggle').setAttribute('aria-expanded', String(open));
      document.getElementById('taskWordBankList').classList.toggle('hidden', !open);
    }

    function toggleWordBank() {
      const open = document.getElementById('wordBankToggle').getAttribute('aria-expanded') !== 'true';
      setWordBankOpen(open);
      if (writingTask) {
        writingTask.wordBankOpen = open;
        saveStudioState();
      }
    }

    function setEmphasisedText(el, text, lang) {
      el.replaceChildren(...String(text).split(/\*([^*\n]+)\*/).map((part, i) => {
        if (i % 2 === 0) return document.createTextNode(part);
        const em = document.createElement('em');
        em.lang = lang || document.getElementById('languageSelect').value;
        em.textContent = part;
        return em;
      }));
    }

    function clearWritingTask() {
      writingTask = null;
      renderWritingTask(null);
      document.getElementById('promptBtnText').textContent = 'New Writing Task';
    }

    function selectTaskLength(length) {
      taskLength = ['short', 'medium', 'long'].includes(length) ? length : 'short';
      try { localStorage.setItem(TASK_LENGTH_KEY, taskLength); } catch (_) {}
      document.querySelectorAll('.length-switch button').forEach(btn => {
        btn.setAttribute('aria-pressed', String(btn.dataset.length === taskLength));
      });
    }

    function selectTextType(value) {
      textType = TEXT_TYPE_NAMES[value] ? value : 'any';
      try { localStorage.setItem(TEXT_TYPE_KEY, textType); } catch (_) {}
      document.getElementById('textTypeSelect').value = textType;
    }

    async function setExample(num) {
      const input = document.getElementById('draftInput');
      const set = EXAMPLES[currentLanguage] || EXAMPLES.de;
      const nextText = set[num] || set[1];
      if (Boolean(input.value.trim()) || isRevision) {
        const ok = await askConfirm({
          title: 'Replace current Draft?',
          message: isRevision
            ? 'Loading an example clears your current Draft and Cards.'
            : 'Loading an example replaces the Draft currently in the editor.',
          confirmLabel: 'Load example',
          cancelLabel: isRevision ? 'Keep revising' : 'Keep Draft'
        });
        if (!ok) return;
      }
      input.value = nextText;
      draftCompleted = false;
      setExamplesOpen(false);
      resetDraftAttempt();
      updateExamplesVisibility();
      updateWordCounter();
      autoResizeDraftInput();
      saveStudioState();
      input.focus();
    }

    function clearCardLocateNotes() {
      const cards = window._lastCards || [];
      for (let i = 0; i < cards.length; i += 1) {
        const note = document.getElementById(`cardLocateNote-${i}`);
        if (note) {
          note.textContent = '';
          note.classList.add('hidden');
        }
      }
    }

    function clearDraftSpotlight() {
      highlightedQuoteRange = null;
      const spotlight = document.getElementById('draftSpotlight');
      const body = document.getElementById('draftSpotlightBody');
      const label = document.getElementById('draftSpotlightLabel');
      if (spotlight) spotlight.classList.add('hidden');
      if (label) label.textContent = '';
      if (body) body.replaceChildren();
    }

    function showDraftSpotlight(result, lang) {
      const spotlight = document.getElementById('draftSpotlight');
      const label = document.getElementById('draftSpotlightLabel');
      const body = document.getElementById('draftSpotlightBody');
      if (!spotlight || !label || !body || !result || !result.found) return;
      const sentence = result.sentence;
      label.textContent = `Sentence ${result.matchedSentenceIndex + 1} in your Draft`;
      body.lang = lang || currentLanguage;
      if (sentence && result.start >= sentence.start && result.end <= sentence.end) {
        const relStart = result.start - sentence.start;
        const relEnd = result.end - sentence.start;
        const before = document.createTextNode(sentence.text.slice(0, relStart));
        const mark = document.createElement('span');
        mark.className = 'error-underline learner-text';
        mark.textContent = sentence.text.slice(relStart, relEnd);
        const after = document.createTextNode(sentence.text.slice(relEnd));
        body.replaceChildren(before, mark, after);
      } else {
        const mark = document.createElement('span');
        mark.className = 'error-underline learner-text';
        mark.textContent = String(document.getElementById('draftInput').value || '').slice(result.start, result.end);
        body.replaceChildren(mark);
      }
      spotlight.classList.remove('hidden');
    }

    function editHighlightedQuote() {
      const textarea = document.getElementById('draftInput');
      if (!textarea) return;
      const range = highlightedQuoteRange;
      clearDraftSpotlight();
      try { textarea.focus({ preventScroll: true }); } catch { textarea.focus(); }
      if (range && range.start >= 0 && range.end >= range.start) {
        textarea.setSelectionRange(range.start, range.end);
      }
    }

    function findQuoteSpanInDraft(text, quote, sentenceIndex) {
      const source = String(text || '');
      const needle = String(quote || '');
      if (!source || !needle) return { found: false, sentences: [] };
      const sentences = getSentenceSpans(source);
      const targetIdx = Number.isInteger(sentenceIndex) && sentenceIndex >= 0 ? sentenceIndex : 0;

      if (targetIdx < sentences.length) {
        const rel = sentences[targetIdx].text.indexOf(needle);
        if (rel !== -1) {
          const start = sentences[targetIdx].start + rel;
          return {
            found: true,
            start,
            end: start + needle.length,
            matchedSentenceIndex: targetIdx,
            sentence: sentences[targetIdx],
            sentences
          };
        }
      }

      const nearby = sentences
        .map((_, idx) => idx)
        .filter(idx => idx !== targetIdx)
        .sort((a, b) => Math.abs(a - targetIdx) - Math.abs(b - targetIdx));
      for (const idx of nearby) {
        const rel = sentences[idx].text.indexOf(needle);
        if (rel !== -1) {
          const start = sentences[idx].start + rel;
          return {
            found: true,
            start,
            end: start + needle.length,
            matchedSentenceIndex: idx,
            sentence: sentences[idx],
            sentences
          };
        }
      }

      const rawIdx = source.indexOf(needle);
      if (rawIdx !== -1) {
        return {
          found: true,
          start: rawIdx,
          end: rawIdx + needle.length,
          matchedSentenceIndex: targetIdx,
          sentence: sentences[targetIdx] || null,
          sentences
        };
      }

      return {
        found: false,
        targetSentence: sentences[targetIdx] || null,
        sentences
      };
    }

    function scrollEditorIntoView() {
      const target = document.getElementById('sheetEditor') || document.getElementById('draftInput');
      if (target && target.scrollIntoView) {
        target.scrollIntoView({
          behavior: prefersReducedMotion() ? 'auto' : 'smooth',
          block: 'center'
        });
      }
    }

    function focusQuoteInDraft(quote, sentenceIndex = 0, options = {}) {
      const textarea = document.getElementById('draftInput');
      if (!textarea) return { found: false };
      const result = findQuoteSpanInDraft(textarea.value, quote, sentenceIndex);
      if (!result.found) return result;
      clearCardLocateNotes();
      scrollEditorIntoView();
      textarea.setSelectionRange(result.start, result.end);
      highlightedQuoteRange = { start: result.start, end: result.end };
      if (options.forceFocus || !isCoarsePointer()) {
        clearDraftSpotlight();
        try { textarea.focus({ preventScroll: true }); } catch { textarea.focus(); }
      } else {
        showDraftSpotlight(result, currentLanguage);
      }
      return result;
    }

    function focusCardQuote(idx) {
      if (analyzing) return;
      const card = window._lastCards && window._lastCards[idx];
      if (!card) return;
      const result = focusQuoteInDraft(card.quote, card.sentence_index);
      if (result && result.found) {
        announce(`Highlighted in Sentence ${result.matchedSentenceIndex + 1}.`);
        return;
      }
      clearDraftSpotlight();
      scrollEditorIntoView();
      const fallbackMsg = result && result.targetSentence
        ? `Already edited in Sentence ${card.sentence_index + 1} — select Check Revision when ready.`
        : 'Already edited in your Draft — select Check Revision when ready.';
      const noteEl = document.getElementById(`cardLocateNote-${idx}`);
      if (noteEl) {
        noteEl.textContent = fallbackMsg;
        noteEl.classList.remove('hidden');
      }
      announce(fallbackMsg);
    }

    function renderConfirmedHypotheses(hypotheses, lang) {
      const confirmedBanner = document.getElementById('confirmedBanner');
      currentConfirmedHypotheses = Array.isArray(hypotheses) ? hypotheses : [];
      if (currentConfirmedHypotheses.length > 0) {
        const pills = currentConfirmedHypotheses.map(
          h => `<code lang="${escapeHtml(lang)}" class="hypothesis-pill learner-text">&#10003; ${escapeHtml(h)}</code>`
        ).join(' ');
        const heading = currentConfirmedHypotheses.length === 1 ? 'Confirmed hypothesis' : 'Confirmed hypotheses';
        confirmedBanner.innerHTML = `${heading}: ${pills}`;
        confirmedBanner.classList.remove('hidden');
      } else {
        confirmedBanner.innerHTML = '';
        confirmedBanner.classList.add('hidden');
      }
      return confirmedBanner.classList.contains('hidden') ? '' : confirmedBanner.textContent;
    }

    function formatCardCountSummary(count) {
      if (attemptNumber >= 3) {
        const revNum = attemptNumber - 2;
        const remaining = `${count} ${count === 1 ? 'Error' : 'Errors'} remaining`;
        const resolved = typeof firstErrorCount === 'number' ? Math.max(0, firstErrorCount - count) : 0;
        if (resolved > 0) {
          return `Revision ${revNum} · ${remaining} (${resolved} resolved since First submission)`;
        }
        return `Revision ${revNum} · ${remaining}`;
      }
      return `${count} ${count === 1 ? 'Error' : 'Errors'} found`;
    }

    function syncCardEditedStates() {
      const cards = window._lastCards || [];
      if (!cards.length) return;
      const textarea = document.getElementById('draftInput');
      const text = textarea ? textarea.value : '';
      cards.forEach((card, idx) => {
        const cardEl = document.getElementById(`card-${idx}`);
        const badge = document.getElementById(`cardEditedBadge-${idx}`);
        if (!cardEl && !badge) return;
        const edited = !findQuoteSpanInDraft(text, card.quote, card.sentence_index).found;
        if (cardEl) cardEl.classList.toggle('is-edited', edited);
        if (badge) badge.classList.toggle('hidden', !edited);
      });
    }

    function markNewCards(cards, previousText) {
      return cards.map(card => card.new_in_revision
        ? { ...card, newKind: previousText && previousText.includes(card.quote) ? 'missed' : 'new' }
        : card);
    }

    const NEW_CARD_LABELS = {
      missed: ['Missed earlier', 'This was in your last Submission too. The last check missed it.'],
      new: ['New in this Revision', "This wasn't in your last Submission. It may have come in with your edit."]
    };

    const LADDER_STEPS = [
      { step: 2, code: 'L1–L2', label: 'Quote' },
      { step: 3, code: 'L3', label: 'Pattern' },
      { step: 4, code: 'L4', label: 'Explanation' },
      { step: 5, code: 'L5', label: 'Correction', title: 'Showing the Correction forfeits Repair credit' }
    ];

    function renderCardLadderHtml(idx, revealed) {
      const current = Math.max(2, Math.min(5, Number(revealed) || 2));
      const items = LADDER_STEPS.map(s => {
        const reached = current >= s.step;
        const isCurrent = current === s.step;
        const classes = ['ladder-step'];
        if (reached) classes.push('is-reached');
        if (isCurrent) classes.push('is-current');
        if (reached && s.step === 4) classes.push('is-hint');
        if (reached && s.step === 5) classes.push('is-answer');
        const titleAttr = s.title ? ` title="${escapeHtml(s.title)}"` : '';
        const ariaCurrent = isCurrent ? ' aria-current="step"' : '';
        return `<li data-step="${s.step}" class="${classes.join(' ')}"${ariaCurrent}${titleAttr}><span class="ladder-code">${s.code}</span><span class="ladder-name">${s.label}</span></li>`;
      }).join('');
      return `<ol id="cardLadder-${idx}" class="card-ladder" aria-label="Feedback Ladder">${items}</ol>`;
    }

    function updateCardLadder(cardIdx, revealed) {
      const ladder = document.getElementById(`cardLadder-${cardIdx}`);
      if (!ladder) return;
      const current = Math.max(2, Math.min(5, Number(revealed) || 2));
      ladder.querySelectorAll('.ladder-step').forEach(el => {
        const step = Number(el.getAttribute('data-step'));
        const reached = current >= step;
        const isCurrent = current === step;
        el.classList.toggle('is-reached', reached);
        el.classList.toggle('is-current', isCurrent);
        el.classList.toggle('is-hint', reached && step === 4);
        el.classList.toggle('is-answer', reached && step === 5);
        if (isCurrent) el.setAttribute('aria-current', 'step');
        else el.removeAttribute('aria-current');
      });
    }

    function renderCards(cards, lang) {
      const resultsSection = document.getElementById('resultsSection');
      const cardsContainer = document.getElementById('cardsContainer');
      const cardCount = document.getElementById('cardCount');
      cardsContainer.innerHTML = '';
      cardCount.textContent = formatCardCountSummary(cards.length);
      resultsSection.classList.remove('hidden');
      window._lastCards = cards;
      const draftLang = escapeHtml(lang);

      cards.forEach((card, idx) => {
        const meta = TAXONOMY_DESCRIPTIONS[card.pattern_code] || { name: card.pattern_code, cefr: "?", summary: "" };
        const revealed = typeof card.revealedRung === 'number' ? card.revealedRung : 2;
        const rung3Open = revealed >= 3;
        const rung4Open = revealed >= 4;
        const rung5Open = revealed >= 5 && typeof card.revealedCorrection === 'string';
        const effectiveRung = rung5Open ? 5 : (rung4Open ? 4 : (rung3Open ? 3 : 2));
        const cardEl = document.createElement('div');
        cardEl.id = `card-${idx}`;
        cardEl.className = "card space-y-3.5";

        cardEl.innerHTML = `
          <div class="space-y-1">
            <div class="flex items-center justify-between gap-3">
              <div class="flex items-center gap-2 min-w-0 flex-wrap">
                <span class="card-sentence">Sentence ${card.sentence_index + 1}</span>
                <span id="cardEditedBadge-${idx}" class="card-edited-badge hidden">Edited · check Revision</span>
                ${NEW_CARD_LABELS[card.newKind] ? `<span class="card-new-badge">${NEW_CARD_LABELS[card.newKind][0]}</span>` : ''}
              </div>
              <button
                type="button"
                onclick="focusCardQuote(${idx})"
                class="card-tool card-header-tool shrink-0"
              >
                Highlight in Draft
              </button>
            </div>
            <div class="card-quote">
              &ldquo;<span class="error-underline learner-text" lang="${draftLang}">${escapeHtml(card.quote)}</span>&rdquo;
            </div>
            ${renderCardLadderHtml(idx, effectiveRung)}
            <p id="cardLocateNote-${idx}" class="hidden card-locate-note"></p>
            ${NEW_CARD_LABELS[card.newKind] ? `<p class="card-new-note">${NEW_CARD_LABELS[card.newKind][1]}</p>` : ''}
          </div>

          <div id="rung3-${idx}" data-rung tabindex="-1" role="group" aria-label="Pattern" class="${rung3Open ? '' : 'hidden-rung '}rung-category">
            <div class="rung3-head flex items-center justify-between gap-2 flex-wrap">
              <div class="flex items-center gap-2 min-w-0 flex-wrap">
                <span class="text-sm font-medium text-notebook-ink">${escapeHtml(meta.name)}</span>
              </div>
              <button
                type="button"
                id="btnRung4-${idx}"
                onclick="revealRung(${idx}, 4)"
                aria-controls="rung4-${idx}"
                class="${rung4Open ? 'hidden ' : ''}rung-reveal px-2.5 py-1"
              >
                Show Explanation &rarr;
              </button>
            </div>
            <p class="rung3-summary text-xs text-lichen-grey">${escapeHtml(meta.summary)}</p>
          </div>

          <div id="rung4-${idx}" data-rung tabindex="-1" role="group" aria-label="Explanation" class="${rung4Open ? '' : 'hidden-rung '}rung-explanation space-y-2">
            <div class="flex items-center justify-between gap-2 flex-wrap">
              <span class="rung-label">Explanation</span>
              <button
                type="button"
                id="btnRung5-${idx}"
                onclick="revealRung(${idx}, 5)"
                aria-controls="rung5-${idx}"
                aria-describedby="rung5Note-${idx}"
                class="${rung5Open ? 'hidden ' : ''}rung-answer-link aria-busy:opacity-60 aria-busy:cursor-progress"
              >
                Show Correction &rarr;
              </button>
            </div>
            <p class="text-sm text-notebook-ink leading-relaxed">${escapeHtml(card.explanation)}</p>
            <p id="rung5Note-${idx}" class="${rung5Open ? 'hidden ' : ''}rung-forfeit-note">Showing the Correction forfeits Repair credit on this Draft.</p>
            <p id="rung5Error-${idx}" class="hidden inline-error"></p>
          </div>

          <div id="rung5-${idx}" data-rung tabindex="-1" role="group" aria-label="Correction" class="${rung5Open ? '' : 'hidden-rung '}rung-correction space-y-1.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="rung-label shrink-0">Correction</span>
              <span id="correction-${idx}" lang="${draftLang}" class="rung-correction-text learner-text min-w-0 font-mono text-sm font-medium">${rung5Open ? escapeHtml(card.revealedCorrection) : ''}</span>
            </div>
            <p class="rung-forfeit-settled">Repair credit forfeited for this Error. Revise it in your Draft above and check again.</p>
          </div>

          <div id="initialBtnBox-${idx}" class="${rung3Open ? 'hidden ' : ''}pt-1">
            <button
              type="button"
              onclick="revealRung(${idx}, 3)"
              aria-controls="rung3-${idx}"
              class="rung-reveal px-3 py-1.5"
            >
              Show Pattern &rarr;
            </button>
          </div>
        `;

        cardsContainer.appendChild(cardEl);
      });
      syncCardEditedStates();
    }

    async function analyzeDraft() {
      if (analyzing) return;
      const input = document.getElementById('draftInput');
      const text = input.value.trim();
      if (!text) {
        showNotice('Write a Draft first, then select Check Writing.', 'info');
        input.focus();
        return;
      }

      const level = currentCefr;
      const lang = currentLanguage;
      const btn = document.getElementById('analyzeBtn');
      const btnText = document.getElementById('btnText');
      const spinner = document.getElementById('btnSpinner');
      const notice = document.getElementById('noticeBanner');
      const confirmedBanner = document.getElementById('confirmedBanner');
      const resultsSection = document.getElementById('resultsSection');
      const cardsContainer = document.getElementById('cardsContainer');
      const cardCount = document.getElementById('cardCount');
      const statusIndicator = document.getElementById('statusIndicator');
      const statusTextEl = document.getElementById('statusText');
      const epoch = draftEpoch;
      const wasRevision = draftId !== null;
      const controller = new AbortController();
      analyzeController = controller;

      analyzing = true;
      btn.disabled = true;
      btnText.textContent = "Checking...";
      statusTextEl.textContent = wasRevision ? 'Checking your Revision…' : 'Checking your Draft…';
      spinner.classList.remove('hidden');
      statusIndicator.classList.remove('hidden');
      notice.classList.add('hidden');
      clearDraftSpotlight();
      if (wasRevision) {
        resultsSection.classList.add('is-checking');
        resultsSection.setAttribute('aria-busy', 'true');
        confirmedBanner.classList.add('is-checking');
      } else {
        confirmedBanner.classList.add('hidden');
        resultsSection.classList.add('hidden');
        cardsContainer.innerHTML = '';
      }
      announce(statusTextEl.textContent);

      try {
        const url = draftId === null ? '/ai/drafts' : `/ai/drafts/${draftId}/submissions`;
        const answersTask = writingTask && writingTask.language === lang && writingTask.cefr_level === level;
        const body = draftId === null
          ? { text: text, target_level: level, language: lang, writing_task_id: answersTask ? writingTask.id : null }
          : { text: text };

        const response = await api(url, { method: 'POST', body, timeout: LLM_TIMEOUT_MS, signal: controller.signal });

        const data = await readJson(response);
        if (epoch !== draftEpoch) return;
        if (!response.ok) {
          if (wasRevision && (response.status === 409 || response.status === 404)) {
            attemptNumber = 1;
            firstErrorCount = null;
            isRevision = false;
            draftId = null;
            submittedText = '';
            currentConfirmedHypotheses = [];
            window._lastCards = [];
            resultsSection.classList.add('hidden');
            cardsContainer.innerHTML = '';
            confirmedBanner.classList.add('hidden');
            confirmedBanner.innerHTML = '';
            updateExamplesVisibility();
            saveStudioState();
            throw new Error('This Draft is already completed or has expired, so your next Submission starts a new Draft.');
          }
          if (!wasRevision && data && data.field === 'writing_task_id') {
            clearWritingTask();
            saveStudioState();
            throw new Error('That Writing Task is no longer available. Select Check Writing again to submit your Draft on its own, or choose New Writing Task.');
          }
          if (response.status === 422 && data && data.field === 'text') {
            throw new Error(data.message);
          }
          if (response.status === 422) {
            throw new Error("Satzwerk couldn't check this Draft just now. Your text is still here, so try again in a moment.");
          }
          throw new Error(statusMessage(response.status, data, SERVER_MESSAGE));
        }

        fetchWeaknesses();
        fetchStreak();

        const confirmedText = renderConfirmedHypotheses(data.confirmed_hypotheses || [], lang);

        if (data.completed || !data.cards || data.cards.length === 0) {
          resultsSection.classList.add('hidden');
          cardsContainer.innerHTML = '';
          const summaryHtml = isRevision
            ? `<strong>Draft completed in Revision ${attemptNumber - 1}.</strong> No Errors remaining.`
            : `<strong>Draft completed</strong> — no Errors found.`;
          notice.className = "notice notice-success notice-complete";
          notice.innerHTML = `<span id="completionSummary">${summaryHtml}</span>`
            + `<button type="button" onclick="generatePrompt()" class="quiet-btn completion-cta shrink-0">New Writing Task</button>`;
          const completionSummary = document.getElementById('completionSummary');
          announce([completionSummary ? completionSummary.textContent : '', confirmedText].filter(Boolean).join(' '));
          attemptNumber = 1;
          firstErrorCount = null;
          isRevision = false;
          draftId = null;
          submittedText = '';
          draftCompleted = true;
          window._lastCards = [];
          updateAttemptUI();
          updateExamplesVisibility();
          saveStudioState();
          scrollResultIntoView(notice);
          return;
        }

        if (!wasRevision) firstErrorCount = data.cards.length;
        draftId = data.draft_id;
        attemptNumber += 1;
        isRevision = true;
        draftCompleted = false;
        updateAttemptUI();
        renderCards(markNewCards(data.cards, submittedText), lang);
        submittedText = text;
        updateExamplesVisibility();
        saveStudioState();
        scrollResultIntoView(resultsSection);

        announce([confirmedText, `${cardCount.textContent}.`].filter(Boolean).join(' '));
      } catch (err) {
        if (err instanceof SessionExpired || epoch !== draftEpoch) return;
        showNotice(friendlyError(err), 'error');
      } finally {
        if (epoch !== draftEpoch) return;
        if (analyzeController === controller) analyzeController = null;
        analyzing = false;
        btn.disabled = false;
        resultsSection.classList.remove('is-checking');
        resultsSection.removeAttribute('aria-busy');
        confirmedBanner.classList.remove('is-checking');
        updateAttemptUI();
        spinner.classList.add('hidden');
        statusIndicator.classList.add('hidden');
      }
    }

    async function revealRung(cardIdx, rungNumber) {
      if (analyzing) return;
      const rungEl = document.getElementById(`rung${rungNumber}-${cardIdx}`);
      if (!rungEl || !rungEl.classList.contains('hidden-rung')) return;
      const card = window._lastCards && window._lastCards[cardIdx];
      if (rungNumber === 5) {
        const target = document.getElementById(`correction-${cardIdx}`);
        const button = document.getElementById(`btnRung5-${cardIdx}`);
        const errorEl = document.getElementById(`rung5Error-${cardIdx}`);
        if (!card || draftId === null || !target || !button || !errorEl) return;
        const key = `${draftEpoch}:${cardIdx}`;
        if (revealing.has(key)) return;
        const epoch = draftEpoch;
        revealing.add(key);
        button.setAttribute('aria-busy', 'true');
        errorEl.classList.add('hidden');
        try {
          const res = await api(`/ai/drafts/${draftId}/cards/${card.id}/correction`, { method: 'POST', timeout: REQUEST_TIMEOUT_MS });
          const data = await readJson(res);
          if (!res.ok) {
            throw new Error(res.status === 409 || res.status === 404
              ? "This Card belongs to an earlier Submission, so its Correction can't be shown. Submit a Revision to get current Cards."
              : statusMessage(res.status, data, SERVER_MESSAGE));
          }
          if (epoch !== draftEpoch) return;
          target.textContent = data.correction;
          card.revealedRung = 5;
          card.revealedCorrection = data.correction;
          saveStudioState();
        } catch (err) {
          if (err instanceof SessionExpired || epoch !== draftEpoch) return;
          errorEl.textContent = friendlyError(err);
          errorEl.classList.remove('hidden');
          announce(errorEl.textContent);
          return;
        } finally {
          revealing.delete(key);
          button.removeAttribute('aria-busy');
        }
      }
      rungEl.classList.remove('hidden-rung');
      if (rungNumber === 3) {
        const initBox = document.getElementById(`initialBtnBox-${cardIdx}`);
        if (initBox) initBox.classList.add('hidden');
        if (card) {
          card.revealedRung = Math.max(card.revealedRung || 2, 3);
          saveStudioState();
        }
      } else if (rungNumber === 4) {
        const btn4 = document.getElementById(`btnRung4-${cardIdx}`);
        if (btn4) btn4.classList.add('hidden');
        if (card) {
          card.revealedRung = Math.max(card.revealedRung || 2, 4);
          saveStudioState();
        }
      } else if (rungNumber === 5) {
        const btn5 = document.getElementById(`btnRung5-${cardIdx}`);
        if (btn5) btn5.classList.add('hidden');
        const note5 = document.getElementById(`rung5Note-${cardIdx}`);
        if (note5) note5.classList.add('hidden');
      }
      updateCardLadder(cardIdx, rungNumber);
      rungEl.focus();
    }

    applyTheme(resolveTheme(), false);
    let savedTaskLength = null;
    try { savedTaskLength = localStorage.getItem(TASK_LENGTH_KEY); } catch (_) {}
    selectTaskLength(savedTaskLength);
    let savedTextType = null;
    try { savedTextType = localStorage.getItem(TEXT_TYPE_KEY); } catch (_) {}
    selectTextType(savedTextType);
    renderExamplePreviews(currentLanguage);
    renderDiacriticKeys(currentLanguage);

    if (session) {
      startStudio();
    } else {
      showAuth(inviteToken ? 'register' : 'signin');
    }
  </script>
</body>
</html>
"""

DEMO_HTML = _DEMO_TEMPLATE.replace("__DEMO_CSS__", DEMO_CSS.strip())
