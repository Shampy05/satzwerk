from pathlib import Path

DEMO_CSS = Path(__file__).with_name("demo.css").read_text()

_DEMO_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Satzwerk</title>
  <link rel="preload" href="/ai/static/fonts/inter-v20-latin.woff2" as="font" type="font/woff2" crossorigin>
  <style>
    :root {
      color-scheme: light;
      --fir-ink: #254b3c;
      --fir-ink-deep: #1b3a2e;
      --notebook-ink: #18231d;
      --bark-ink: #3d4a42;
      --lichen-grey: #626f67;
      --page-white: #ffffff;
      --margin-wash: #fbfcf9;
      --sage-paper: #f4f6f1;
      --leaf-wash: #e8f1e9;
      --rule-line: #e3e9e3;
      --stem-border: #dce5dc;
      --focus-moss: #5e8f71;
      --error-rose: #e11d48;
      --hint-amber-wash: #fffbeb;
      --hint-amber-edge: #fde68a;
      --hint-amber-ink: #92400e;
      --answer-green-wash: #ecfdf5;
      --answer-green-edge: #a7f3d0;
      --answer-green-ink: #065f46;
      --alert-wash: #fdf1ef;
      --alert-edge: #f2cdc6;
      --alert-ink: #8a2c1f;
      --r-segment: 7px;
      --r-tile: 8px;
      --r-control: 10px;
      --r-field: 12px;
      --r-card: 16px;
      --r-sheet: 22px;
      --r-pill: 999px;
      --serif: Georgia, 'Times New Roman', serif;
    }
    body {
      background: var(--sage-paper);
      color: var(--notebook-ink);
      -webkit-font-smoothing: antialiased;
    }
    header.max-w-2xl {
      max-width: 1120px;
      padding-top: 28px;
      padding-bottom: 22px;
    }
    .brand-mark {
      width: 34px;
      height: 34px;
      border-radius: 11px;
      background: var(--fir-ink);
      display: grid;
      place-items: center;
      box-shadow: 0 5px 14px #254b3c24;
      font-size: 0;
    }
    .brand-mark::after {
      content: 'S';
      color: white;
      font-family: var(--serif);
      font-size: 21px;
      line-height: 1;
    }
    .brand-name { color: var(--notebook-ink); font-size: 19px; font-weight: 600; letter-spacing: -.04em; }
    .account-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      min-height: 40px;
      padding: 4px 12px 4px 4px;
      border: 1px solid var(--stem-border);
      border-radius: 999px;
      background: var(--page-white);
      color: var(--notebook-ink);
      font-size: 13px;
      font-weight: 500;
      transition: background .15s;
    }
    .account-btn[aria-expanded="true"] { background: var(--leaf-wash); }
    .account-avatar {
      width: 30px;
      height: 30px;
      border-radius: 999px;
      background: var(--fir-ink);
      color: white;
      display: grid;
      place-items: center;
      font-size: 13px;
      font-weight: 600;
      text-transform: uppercase;
    }
    .account-name { max-width: 14ch; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .streak-badge {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      min-height: 40px;
      padding: 0 12px;
      border: 1px solid #d5e2d6;
      border-radius: 999px;
      background: var(--leaf-wash);
      color: var(--fir-ink);
      font-size: 13px;
      font-weight: 600;
      white-space: nowrap;
    }
    .streak-badge.hidden { display: none; }
    .streak-dots { display: inline-flex; gap: 3px; }
    .streak-dot { width: 7px; height: 7px; border-radius: 999px; border: 1.5px solid var(--fir-ink); opacity: .4; }
    .streak-dot.is-on { background: var(--fir-ink); opacity: 1; }
    .quiet-btn {
      min-height: 40px;
      padding: 0 14px;
      border: 1px solid #d5e2d6;
      border-radius: 10px;
      color: var(--fir-ink);
      font-size: 13px;
      font-weight: 500;
      transition: background .15s;
    }

    .auth-view {
      min-height: 100vh;
      min-height: 100dvh;
      display: flex;
      justify-content: center;
      align-items: flex-start;
      padding: 64px 16px 48px;
    }
    .auth-shell { width: 100%; max-width: 420px; }
    .auth-brand { display: flex; align-items: center; justify-content: center; gap: 10px; margin-bottom: 24px; }
    .auth-card {
      background: var(--page-white);
      border: 1px solid var(--stem-border);
      border-radius: 22px;
      box-shadow: 0 18px 55px #213b2c0d, 0 2px 8px #213b2c05;
      padding: 32px 30px 26px;
    }
    .auth-title { font-family: var(--serif); font-size: 28px; line-height: 1.2; letter-spacing: -.02em; color: var(--notebook-ink); }
    .auth-lede { margin-top: 8px; color: var(--lichen-grey); font-size: 14.5px; line-height: 1.55; }
    .auth-field { display: block; margin-top: 18px; }
    .auth-field > span { display: block; margin-bottom: 6px; color: var(--bark-ink); font-size: 13px; font-weight: 500; }
    .auth-input {
      width: 100%;
      height: 48px;
      padding: 0 14px;
      border: 1px solid #d5ded5;
      border-radius: 12px;
      background: var(--margin-wash);
      color: var(--notebook-ink);
      font-size: 16px;
      transition: border-color .15s, box-shadow .15s, background .15s;
    }
    .auth-input::placeholder { color: #a7b1a8; }
    .auth-input:focus { outline: none; border-color: var(--fir-ink); background: var(--page-white); box-shadow: 0 0 0 3px #254b3c1f; }
    .auth-input.code-input { font-family: 'JetBrains Mono', monospace; font-size: 24px; letter-spacing: .45em; text-align: center; padding-left: calc(14px + .45em); }
    .auth-hint { margin-top: 6px; color: var(--lichen-grey); font-size: 12.5px; }
    .auth-primary {
      width: 100%;
      min-height: 48px;
      margin-top: 24px;
      border-radius: 12px;
      background: var(--fir-ink);
      color: white;
      font-size: 15px;
      font-weight: 500;
      box-shadow: 0 4px 10px #254b3c1c;
      transition: background .15s;
    }
    .auth-primary:disabled { opacity: .7; cursor: progress; }
    .auth-row { margin-top: 12px; display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 4px; color: var(--lichen-grey); font-size: 14px; }
    .auth-link {
      min-height: 44px;
      padding: 0 4px;
      color: var(--fir-ink);
      font-weight: 500;
      text-decoration: underline;
      text-decoration-color: #254b3c55;
      text-underline-offset: 3px;
    }
    .auth-link:disabled { opacity: .6; cursor: progress; }
    .auth-message { margin-bottom: 20px; padding: 11px 14px; border-radius: 12px; font-size: 14px; line-height: 1.45; }
    .auth-message.error { background: var(--alert-wash); border: 1px solid var(--alert-edge); color: var(--alert-ink); }
    .auth-message.success { background: var(--leaf-wash); border: 1px solid #cfe3d3; color: #1f4a33; }
    .auth-message.info { background: #f7f5ee; border: 1px solid #e7e1cc; color: #5c5132; }
    .auth-footnote { margin-top: 22px; text-align: center; color: var(--lichen-grey); font-size: 13px; line-height: 1.5; }
    .level-label { color: var(--lichen-grey); font-size: 11px; font-weight: 600; letter-spacing: .07em; text-transform: uppercase; }
    .level-help { color: var(--lichen-grey); font-size: 12px; line-height: 1.35; white-space: nowrap; }
    .length-hint { margin-top: 2px; color: var(--lichen-grey); font-size: 12px; }
    main.max-w-2xl { max-width: 920px; padding-bottom: 72px; }
    .ledger-drawer {
      padding: 16px;
      border: 1px solid var(--stem-border);
      border-radius: var(--r-card);
      background: var(--page-white);
      box-shadow: 0 12px 32px #213b2c0a;
    }
    main > div:nth-child(2) {
      border-radius: 22px;
      border: 1px solid var(--stem-border);
      box-shadow: 0 18px 55px #213b2c0d, 0 2px 8px #213b2c05;
    }
    main > div:nth-child(2) > div:first-child {
      background: var(--margin-wash);
      padding: 20px 26px;
    }
    main > div:nth-child(2) > div:nth-child(2) { padding: 18px 26px; }
    main > div:nth-child(2) > div:nth-child(4) { padding: 27px 30px; }
    main > div:nth-child(2) > div:last-child {
      padding: 16px 26px;
      background: var(--margin-wash);
    }
    #draftInput {
      min-height: 150px;
      color: var(--notebook-ink);
      font-family: var(--serif);
      font-size: clamp(20px, 2.5vw, 25px);
      line-height: 1.7;
      letter-spacing: -.015em;
      caret-color: var(--fir-ink);
    }
    #draftInput::placeholder { color: #a7b1a8; }
    #draftInput:focus { outline: none; }
    .task-section-label {
      color: var(--lichen-grey);
      font-size: 11px;
      font-weight: 500;
      letter-spacing: .02em;
      text-transform: uppercase;
    }
    .requirement {
      display: flex;
      align-items: flex-start;
      gap: 9px;
      font-size: 13px;
      line-height: 1.5;
      color: #2f3a33;
    }
    .requirement-box {
      flex: none;
      width: 14px;
      height: 14px;
      margin-top: 3px;
      border: 1.5px solid #9fb5a4;
      border-radius: 4px;
    }
    .requirement-pattern {
      display: inline-block;
      margin-left: 6px;
      padding: 1px 7px;
      border: 1px solid #dce7dc;
      border-radius: 999px;
      background: #f0f5ef;
      color: #315642;
      font-size: 11.5px;
      max-width: 100%;
    }
    .word-bank {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
      gap: 6px;
    }
    .word-bank-entry {
      padding: 6px 9px;
      border: 1px solid #e4e9e4;
      border-radius: 8px;
      background: #fff;
      font-size: 13px;
      line-height: 1.35;
    }
    .word-bank-entry .lemma { color: #1f2a23; font-weight: 500; }
    .word-bank-entry .gloss { color: var(--lichen-grey); font-size: 12px; }
    .length-switch {
      display: inline-flex;
      padding: 2px;
      border: 1px solid #e4e4e7;
      border-radius: 9px;
      background: #fff;
    }
    .length-switch button {
      min-height: 30px;
      padding: 0 10px;
      border-radius: 7px;
      color: #52525b;
      font-size: 12px;
    }
    .length-switch button[aria-pressed="true"] {
      background: #f0f5ef;
      color: #254b3c;
      font-weight: 500;
    }
    #analyzeBtn {
      background: var(--fir-ink);
      border-radius: 10px;
      padding: 11px 17px;
      font-size: 13px;
      box-shadow: 0 4px 10px #254b3c1c;
    }
    #promptBtn {
      color: var(--fir-ink);
      border-color: #d5e2d6;
      border-radius: 9px;
      padding: 8px 11px;
      box-shadow: none;
    }
    .lang-btn, .cefr-btn { border-radius: 7px; }
    .lang-btn.bg-white, .cefr-btn.bg-white { color: var(--fir-ink); }
    .error-underline {
      text-decoration: underline;
      text-decoration-color: var(--error-rose);
      text-decoration-style: wavy;
      text-decoration-thickness: 1.5px;
      text-underline-offset: 4px;
    }
    .card {
      padding: 22px;
      border: 1px solid var(--rule-line);
      border-radius: var(--r-card);
      background: var(--page-white);
      box-shadow: 0 8px 22px #213b2c08;
    }
    .card-sentence { color: var(--lichen-grey); font-size: 12px; font-weight: 500; }
    .card-quote { color: var(--notebook-ink); font-size: 16px; font-weight: 500; line-height: 1.5; }
    .card-tool {
      padding: 4px 10px;
      border-radius: var(--r-tile);
      color: var(--lichen-grey);
      font-size: 12px;
      font-weight: 500;
      transition: background .15s, color .15s;
    }
    .rung-reveal {
      border-radius: var(--r-tile);
      background: var(--sage-paper);
      color: var(--bark-ink);
      font-size: 12px;
      font-weight: 500;
      transition: background .15s, color .15s;
    }
    .rung-category { padding-top: 12px; border-top: 1px solid var(--rule-line); }
    .code-badge {
      padding: 2px 8px;
      border: 1px solid var(--stem-border);
      border-radius: var(--r-segment);
      background: var(--sage-paper);
      color: var(--notebook-ink);
      font-family: 'JetBrains Mono', monospace;
      font-size: 12px;
      font-weight: 500;
    }
    .rung-explanation, .rung-correction { padding: 14px; border: 1px solid; border-radius: var(--r-field); }
    .rung-explanation { border-color: var(--hint-amber-edge); background: var(--hint-amber-wash); }
    .rung-correction { border-color: var(--answer-green-edge); background: var(--answer-green-wash); }
    .rung-label { font-size: 12px; font-weight: 500; }
    .rung-explanation .rung-label, .rung-answer-link { color: var(--hint-amber-ink); }
    .rung-correction .rung-label, .rung-correction-text { color: var(--answer-green-ink); }
    .rung-answer-link { border-radius: var(--r-segment); font-size: 12px; font-weight: 500; text-underline-offset: 3px; }
    .revision-banner {
      border-bottom: 1px solid var(--hint-amber-edge);
      background: var(--hint-amber-wash);
      color: var(--hint-amber-ink);
    }
    .banner-link { color: inherit; font-weight: 500; text-decoration: underline; text-underline-offset: 2px; }
    .attempt-badge {
      padding: 2px 9px;
      border: 1px solid var(--hint-amber-edge);
      border-radius: var(--r-pill);
      background: var(--hint-amber-wash);
      color: var(--hint-amber-ink);
      font-size: 12px;
      font-weight: 500;
    }
    .confirmed-banner {
      padding: 10px 14px;
      border: 1px solid var(--answer-green-edge);
      border-radius: var(--r-field);
      background: var(--answer-green-wash);
      color: var(--answer-green-ink);
      font-size: 12px;
    }
    .hypothesis-pill {
      display: inline-block;
      padding: 2px 8px;
      border: 1px solid var(--answer-green-edge);
      border-radius: var(--r-pill);
      background: var(--page-white);
      color: var(--answer-green-ink);
      font-family: 'JetBrains Mono', monospace;
      font-size: 12px;
    }
    .notice { padding: 16px; border: 1px solid; border-radius: var(--r-card); font-size: 14px; line-height: 1.5; }
    .notice-success { border-color: var(--answer-green-edge); background: var(--answer-green-wash); color: var(--answer-green-ink); }
    .notice-error { border: 1px solid var(--alert-edge); background: var(--alert-wash); color: var(--alert-ink); }
    .notice-info { border: 1px solid var(--stem-border); background: var(--margin-wash); color: var(--notebook-ink); }
    button { -webkit-tap-highlight-color: transparent; }
    .is-checking {
      opacity: .55;
      pointer-events: none;
      transition: opacity .15s;
    }
    .example-trigger {
      padding: 6px 10px;
      border-radius: var(--r-tile);
      color: var(--lichen-grey);
      font-size: 12px;
      font-weight: 500;
      transition: background .15s, color .15s;
    }
    .example-trigger[aria-expanded="true"] {
      background: var(--leaf-wash);
      color: var(--fir-ink);
    }
    .example-chip {
      padding: 6px 10px;
      border: 1px solid var(--stem-border);
      border-radius: var(--r-tile);
      background: var(--page-white);
      color: var(--bark-ink);
      font-size: 12px;
      font-weight: 500;
      transition: background .15s, color .15s;
    }
    .confirm-backdrop {
      position: fixed;
      inset: 0;
      z-index: 50;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
      background: color-mix(in srgb, var(--notebook-ink) 32%, transparent);
    }
    .confirm-backdrop.hidden { display: none; }
    .confirm-dialog {
      width: 100%;
      max-width: 400px;
      padding: 22px;
      border: 1px solid var(--stem-border);
      border-radius: var(--r-card);
      background: var(--page-white);
      box-shadow: 0 18px 55px #213b2c0d, 0 2px 8px #213b2c05;
    }
    .confirm-title {
      color: var(--notebook-ink);
      font-size: 16px;
      font-weight: 500;
      line-height: 1.5;
    }
    .confirm-body {
      margin-top: 6px;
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
      min-height: 40px;
      padding: 0 16px;
      border-radius: var(--r-control);
      background: var(--fir-ink);
      color: var(--page-white);
      font-size: 14px;
      font-weight: 500;
      box-shadow: 0 4px 10px #254b3c1c;
      transition: background .15s;
    }
    button:focus-visible, input:focus-visible, textarea:focus-visible, [data-rung]:focus-visible {
      outline: 3px solid var(--focus-moss);
      outline-offset: 3px;
    }
    @media (hover: hover) {
      .account-btn:hover, .quiet-btn:hover, #promptBtn:hover { background: var(--leaf-wash); }
      .example-trigger:hover, .example-chip:hover { background: var(--leaf-wash); color: var(--fir-ink); }
      .auth-primary:hover, #analyzeBtn:hover, .confirm-primary:hover { background: var(--fir-ink-deep); }
      .auth-link:hover { text-decoration-color: var(--fir-ink); }
      .card-tool:hover { background: var(--sage-paper); color: var(--notebook-ink); }
      .rung-reveal:hover { background: var(--rule-line); color: var(--notebook-ink); }
      .rung-answer-link:hover { text-decoration: underline; }
      .banner-link:hover { text-decoration-thickness: 2px; }
    }
    @media (max-width: 640px), (pointer: coarse) {
      .lang-btn, .cefr-btn { min-height: 44px; padding-left: 12px; padding-right: 12px; font-size: 13px; }
      .length-switch button { min-height: 44px; padding: 0 12px; font-size: 13px; }
      .account-btn, .quiet-btn, .streak-badge, .confirm-primary { min-height: 44px; }
      .account-avatar { width: 34px; height: 34px; }
      #analyzeBtn, #promptBtn, #cardsContainer button, #revisionBanner button,
      main > div:nth-child(2) > div:last-child button { min-height: 44px; }
    }
    @media (max-width: 640px) {
      header.max-w-2xl { padding-top: 16px; padding-bottom: 16px; flex-wrap: wrap; row-gap: 14px; }
      .header-account { order: 2; margin-left: auto; }
      .account-btn { padding: 4px; }
      .account-name { display: none; }
      .studio-controls { order: 3; width: 100%; justify-content: space-between; align-items: flex-start; }
      .level-group { align-items: flex-end; min-width: 0; }
      .level-help { white-space: normal; text-align: right; }
      .auth-view { padding-top: 32px; }
      .auth-card { padding: 26px 20px 20px; border-radius: 18px; }
      main > div:nth-child(2) > div:first-child { padding: 16px 18px; }
      main > div:nth-child(2) > div:nth-child(4) { padding: 20px 19px; }
      main > div:nth-child(2) > div:last-child { padding: 14px 18px; flex-direction: column; align-items: stretch; }
      .draft-examples { gap: 6px; }
      .confirm-actions > button { flex: 1 1 auto; justify-content: center; }
      .task-controls { width: 100%; }
      .task-controls > * { flex: 1 1 auto; }
      .length-switch button { flex: 1; }
      #promptBtn { justify-content: center; }
      .draft-actions { margin-left: 0; width: 100%; }
      .draft-actions #analyzeBtn { flex: 1; justify-content: center; font-size: 15px; }
      #draftInput { min-height: 180px; }
    }
    .hidden-rung {
      display: none !important;
    }
    .learner-text, .requirement, .word-bank-entry, #promptText, #noticeBanner, #taskError {
      overflow-wrap: anywhere;
    }
    [data-rung]:focus:not(:focus-visible) { outline: none; }
    .inline-error { color: var(--alert-ink); font-size: 12.5px; line-height: 1.45; }
  </style>
  <style>__DEMO_CSS__</style>
</head>
<body class="min-h-screen font-sans">

  <main id="authView" class="auth-view hidden">
    <div class="auth-shell">
      <div class="auth-brand">
        <div class="brand-mark" aria-hidden="true"></div>
        <span class="brand-name">Satzwerk</span>
      </div>

      <div class="auth-card">
        <p id="authMessage" class="auth-message hidden" role="status" aria-live="polite"></p>

        <form data-panel="signin" class="auth-panel" onsubmit="submitSignIn(event)">
          <h1 class="auth-title">Welcome back</h1>
          <p class="auth-lede">Write in German or French, then find and fix your own mistakes.</p>
          <label class="auth-field">
            <span>Email or username</span>
            <input id="signinIdentifier" class="auth-input" name="username" autocomplete="username" autocapitalize="off" spellcheck="false" required>
          </label>
          <label class="auth-field">
            <span>Password</span>
            <input id="signinPassword" class="auth-input" type="password" name="password" autocomplete="current-password" required>
          </label>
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
          <label class="auth-field">
            <span>Password</span>
            <input id="registerPassword" class="auth-input" type="password" name="new-password" autocomplete="new-password" minlength="8" maxlength="72" required>
            <p class="auth-hint">At least 8 characters.</p>
          </label>
          <button type="submit" class="auth-primary">Create account</button>
          <div class="auth-row">
            <span>Already have an account?</span>
            <button type="button" class="auth-link" onclick="showAuth('signin')">Sign in</button>
          </div>
        </form>

        <form data-panel="verify" class="auth-panel" onsubmit="submitVerify(event)">
          <h1 class="auth-title">Check your email</h1>
          <p class="auth-lede">We sent a 6-digit code to <strong id="verifyTarget" class="font-medium text-zinc-800"></strong>. It's valid for 15 minutes.</p>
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
  <header class="max-w-2xl mx-auto px-4 pt-8 pb-4 flex items-center justify-between gap-3">
    <div class="flex items-center gap-2.5">
      <div class="brand-mark" aria-hidden="true"></div>
      <h1 class="brand-name">Satzwerk</h1>
    </div>

    <div class="studio-controls flex items-center gap-2 ml-auto">
      <div class="inline-flex bg-zinc-200/70 p-0.5 rounded-lg text-xs font-medium" role="group" aria-label="Writing language">
        <button type="button" onclick="selectLanguage('de')" data-lang="de" aria-pressed="true" class="lang-btn px-2.5 py-1 rounded-md transition bg-white text-zinc-900 shadow-sm">German</button>
        <button type="button" onclick="selectLanguage('fr')" data-lang="fr" aria-pressed="false" class="lang-btn px-2.5 py-1 rounded-md transition text-zinc-600 hover:text-zinc-900">French</button>
      </div>
      <select id="languageSelect" onchange="selectLanguage(this.value)" class="sr-only" aria-hidden="true" tabindex="-1">
        <option value="de" selected>de</option>
        <option value="fr">fr</option>
      </select>

      <div class="level-group flex flex-col items-center gap-1">
        <span class="level-label">Writing level</span>
        <div class="inline-flex bg-zinc-200/70 p-0.5 rounded-lg text-xs font-medium" role="group" aria-label="Choose your writing level">
          <button type="button" onclick="selectCefr('A1')" data-cefr="A1" aria-pressed="false" class="cefr-btn px-2 py-1 rounded-md transition text-zinc-600 hover:text-zinc-900">A1</button>
          <button type="button" onclick="selectCefr('A2')" data-cefr="A2" aria-pressed="false" class="cefr-btn px-2 py-1 rounded-md transition text-zinc-600 hover:text-zinc-900">A2</button>
          <button type="button" onclick="selectCefr('B1')" data-cefr="B1" aria-pressed="true" class="cefr-btn px-2 py-1 rounded-md transition bg-white text-zinc-900 shadow-sm">B1</button>
          <button type="button" onclick="selectCefr('B2')" data-cefr="B2" aria-pressed="false" class="cefr-btn px-2 py-1 rounded-md transition text-zinc-600 hover:text-zinc-900">B2</button>
        </div>
        <span id="levelStatus" class="level-help" aria-live="polite">For feedback and new Writing Tasks</span>
      </div>
      <select id="cefrSelect" onchange="selectCefr(this.value)" class="sr-only" aria-hidden="true" tabindex="-1">
        <option value="A1">A1</option>
        <option value="A2">A2</option>
        <option value="B1" selected>B1</option>
        <option value="B2">B2</option>
      </select>

    </div>

    <div class="header-account flex items-center gap-2">
    <span id="streakBadge" class="streak-badge hidden">
      <span id="streakText" class="sr-only"></span>
      <span id="streakWeeks" aria-hidden="true"></span>
      <span id="streakDots" class="streak-dots" aria-hidden="true"></span>
    </span>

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
    </div>
  </header>

  <main class="max-w-2xl mx-auto px-4 pb-16 space-y-5">

    <div id="ledgerDrawer" class="ledger-drawer hidden space-y-3">
      <div class="flex items-center justify-between gap-3">
        <div class="min-w-0">
          <div class="text-xs text-lichen-grey">Signed in as</div>
          <div id="drawerName" class="text-sm font-medium text-notebook-ink truncate"></div>
          <div id="drawerEmail" class="text-xs text-lichen-grey truncate"></div>
        </div>
        <button type="button" onclick="signOut()" class="quiet-btn shrink-0">Log out</button>
      </div>
      <p id="drawerStreak" class="hidden pt-3 border-t border-rule-line text-sm text-bark-ink"></p>
      <div class="pt-3 border-t border-rule-line space-y-2">
        <span class="text-xs font-medium text-bark-ink">Error Ledger · your top Weaknesses</span>
        <div id="ledgerBadges" class="flex items-center gap-1.5 flex-wrap text-xs text-lichen-grey"></div>
      </div>
    </div>

    <div class="bg-white rounded-2xl border border-zinc-200/90 shadow-sm overflow-hidden">

      <div class="px-5 py-3.5 bg-zinc-50/70 border-b border-zinc-100 flex items-center justify-between gap-3 flex-wrap">
        <div>
          <h2 class="text-xs font-medium text-zinc-500">Writing Task</h2>
          <p id="lengthHint" class="length-hint" aria-live="polite"></p>
        </div>
        <div class="task-controls flex items-center gap-2 flex-wrap ml-auto">
        <div class="length-switch" role="group" aria-label="Task length">
          <button type="button" data-length="short" onclick="selectTaskLength('short')" aria-describedby="lengthHint">Short</button>
          <button type="button" data-length="medium" onclick="selectTaskLength('medium')" aria-describedby="lengthHint">Medium</button>
          <button type="button" data-length="long" onclick="selectTaskLength('long')" aria-describedby="lengthHint">Long</button>
        </div>
        <button
          id="promptBtn"
          type="button"
          onclick="generatePrompt()"
          class="inline-flex items-center gap-1.5 text-xs font-medium text-zinc-700 hover:text-zinc-950 bg-white hover:bg-zinc-50 border border-zinc-200/90 rounded-lg px-2.5 py-1 transition"
        >
          <svg id="promptSpinner" class="hidden animate-spin w-3 h-3 text-zinc-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="9" stroke-opacity="0.25"></circle>
            <path d="M21 12a9 9 0 0 1-9 9"></path>
          </svg>
          <span id="promptBtnText">New Writing Task</span>
        </button>
        </div>
      </div>

      <div id="promptBox" class="hidden px-5 py-3.5 bg-zinc-50/40 border-b border-zinc-100 space-y-3">
        <p id="taskError" class="hidden notice-error px-3.5 py-2.5 rounded-xl text-sm"></p>
        <p id="promptText" class="text-sm text-zinc-700 leading-relaxed"></p>
        <div id="taskRequirements" class="hidden space-y-1.5">
          <div class="task-section-label">Include</div>
          <ul id="taskRequirementList" class="space-y-1.5"></ul>
        </div>
        <div id="taskWordBank" class="hidden space-y-1.5">
          <div class="task-section-label">Word bank</div>
          <div id="taskWordBankList" class="word-bank"></div>
        </div>
        <p id="promptLevelNote" class="hidden text-xs text-hint-amber-ink"></p>
      </div>

      <div id="revisionBanner" class="revision-banner hidden px-5 py-2.5 flex items-center justify-between gap-3 text-xs">
        <span>
          <strong class="font-medium">Revision mode:</strong> Use the feedback below to fix your draft and check again.
        </span>
        <button
          type="button"
          onclick="confirmStartOver()"
          class="banner-link text-xs shrink-0"
        >
          Start over
        </button>
      </div>

      <div class="p-5">
        <textarea
          id="draftInput"
          rows="4"
          lang="de"
          spellcheck="false"
          autocapitalize="off"
          oninput="onDraftInput()"
          onkeydown="handleEditorKeydown(event)"
          class="w-full bg-transparent focus:outline-none resize-y"
          placeholder="Write a sentence or short paragraph..."
        ></textarea>
      </div>

      <div id="confirmedBanner" class="confirmed-banner hidden mx-5 mb-4"></div>

      <div class="px-5 py-3 bg-zinc-50/50 border-t border-zinc-100 flex items-center justify-between flex-wrap gap-3">
        <div id="examplesWrap" class="draft-examples flex items-center gap-1.5 flex-wrap" onkeydown="handleExamplesKeydown(event)">
          <button
            id="examplesToggleBtn"
            type="button"
            onclick="toggleExamples()"
            aria-expanded="false"
            aria-controls="examplesTray"
            class="example-trigger"
          >
            Try an example
          </button>
          <div id="examplesTray" class="hidden flex items-center gap-1.5 flex-wrap" role="group" aria-label="Example Drafts">
            <button type="button" onclick="setExample(1)" class="example-chip">Example 1</button>
            <button type="button" onclick="setExample(2)" class="example-chip">?Unsure? words</button>
            <button type="button" onclick="setExample(3)" class="example-chip">Clean sentence</button>
          </div>
        </div>

        <div class="draft-actions flex items-center gap-2.5 ml-auto">
          <span id="attemptBadge" class="attempt-badge hidden"></span>
          <button
            id="analyzeBtn"
            type="button"
            onclick="analyzeDraft()"
            class="px-4 py-2 rounded-xl bg-zinc-900 hover:bg-zinc-800 text-white text-xs font-medium transition inline-flex items-center gap-2"
          >
            <svg id="btnSpinner" class="hidden animate-spin w-3.5 h-3.5 text-white" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="9" stroke-opacity="0.25"></circle>
              <path d="M21 12a9 9 0 0 1-9 9"></path>
            </svg>
            <span id="btnText">Check Writing</span>
          </button>
        </div>
      </div>
    </div>

    <div id="statusIndicator" class="hidden text-center py-2 text-xs text-lichen-grey animate-pulse">
      <span id="statusText">Checking grammar...</span>
    </div>

    <div id="noticeBanner" class="notice hidden"></div>

    <div id="resultsSection" class="hidden space-y-3">
      <div class="flex items-center justify-between px-1">
        <h2 class="text-xs font-medium text-lichen-grey">Feedback</h2>
        <span id="cardCount" class="text-xs text-lichen-grey"></span>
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
      "FR-ORTH": { name: "Accents & Elision", cefr: "A1", summary: "Check accents (é/è/ê/ç) and elision before a vowel (j'/l'/qu'/n')." },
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

    let attemptNumber = 1;
    let analyzing = false;
    let analyzeController = null;
    let draftEpoch = 0;
    const revealing = new Set();
    let isRevision = false;
    let draftId = null;
    let draftCompleted = false;
    let currentConfirmedHypotheses = [];
    let writingTask = null;
    let currentLanguage = 'de';
    let currentCefr = 'B1';
    let storageAvailable = true;
    const TASK_LENGTH_KEY = 'satzwerk.taskLength';
    const TASK_LENGTH_SENTENCES = { short: '2–3', medium: '4–6', long: '8–12' };
    let taskLength = 'short';

    const SESSION_KEY = 'satzwerk.session';
    const INVITE_KEY = 'satzwerk.invite';
    const STUDIO_KEY_PREFIX = 'satzwerk.studio.';
    const LAST_USER_ID_KEY = 'satzwerk.lastUserId';

    let session = loadSession();
    let account = null;
    let lastUserId = null;
    let restoredUserId = null;
    let pendingSignIn = null;
    let inviteToken = takeInviteFromUrl();
    let refreshing = null;
    let confirmPending = null;
    let confirmOpener = null;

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

    function showAuth(panel, message = null, kind = 'info') {
      if (panel === 'register' && !inviteToken) panel = 'signin';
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
          scenario: writingTask.scenario,
          requirements: writingTask.requirements || [],
          word_bank: writingTask.word_bank || []
        } : null,
        revision: isRevision && draftId !== null ? {
          draftId,
          attemptNumber,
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

    function updateExamplesVisibility() {
      const isEmpty = !document.getElementById('draftInput').value.trim() && !isRevision;
      const wrap = document.getElementById('examplesWrap');
      if (!isEmpty) setExamplesOpen(false);
      wrap.classList.toggle('hidden', !isEmpty);
    }

    function onDraftInput() {
      draftCompleted = false;
      updateExamplesVisibility();
      saveStudioState();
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
      const badge = document.getElementById('streakBadge');
      const drawerStreak = document.getElementById('drawerStreak');
      badge.classList.toggle('hidden', !streak);
      drawerStreak.classList.toggle('hidden', !streak);
      if (!streak) return;
      const weeks = streak.streak_weeks;
      const days = streak.practice_days_this_week;
      const needed = streak.days_needed;
      const label = `${weeks === 0 ? 'No Streak yet' : `${weeks}-week Streak`}. `
        + `${days} of ${needed} Practice ${needed === 1 ? 'day' : 'days'} this week.`;
      badge.title = label;
      drawerStreak.textContent = label;
      document.getElementById('streakText').textContent = label;
      document.getElementById('streakWeeks').textContent = `${weeks} wk`;
      document.getElementById('streakDots').replaceChildren(
        ...Array.from({ length: needed }, (_, i) => {
          const dot = document.createElement('span');
          dot.className = i < days ? 'streak-dot is-on' : 'streak-dot';
          return dot;
        })
      );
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
      clearWritingTask();
      document.getElementById('ledgerBadges').innerHTML = '';
      document.getElementById('draftInput').value = '';
      draftCompleted = false;
      setExamplesOpen(false);
      resetDraftAttempt();
      updateExamplesVisibility();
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
            scenario: rawTask.scenario,
            requirements: Array.isArray(rawTask.requirements) ? rawTask.requirements : [],
            word_bank: Array.isArray(rawTask.word_bank) ? rawTask.word_bank : []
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
        isRevision = true;
        updateAttemptUI();
        const confirmed = Array.isArray(validRev.confirmedHypotheses) ? validRev.confirmedHypotheses : [];
        renderConfirmedHypotheses(confirmed, lang);
        renderCards(validRev.cards, lang);
      } else {
        resetDraftAttempt();
      }
      updateExamplesVisibility();
      restoredUserId = userId;
    }

    function endSession(message) {
      resolveConfirm(false);
      saveSession(null);
      saveLastUserId(null);
      account = null;
      renderAccount();
      renderStreak(null);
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

    window.addEventListener('storage', event => {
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

    function applyLanguageUI(lang) {
      const validLang = lang === 'fr' ? 'fr' : 'de';
      currentLanguage = validLang;
      document.getElementById('languageSelect').value = validLang;
      document.getElementById('draftInput').lang = validLang;
      document.querySelectorAll('.lang-btn').forEach(btn => {
        const selected = btn.getAttribute('data-lang') === validLang;
        btn.className = selected
          ? "lang-btn px-2.5 py-1 rounded-md transition bg-white text-zinc-900 shadow-sm"
          : "lang-btn px-2.5 py-1 rounded-md transition text-zinc-600 hover:text-zinc-900";
        btn.setAttribute('aria-pressed', String(selected));
      });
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
      saveStudioState();
      if (account) fetchWeaknesses();
    }

    function updatePromptLevelNote() {
      const promptNote = document.getElementById('promptLevelNote');
      if (writingTask && writingTask.cefr_level !== currentCefr && !document.getElementById('promptBox').classList.contains('hidden')) {
        promptNote.textContent = `This Writing Task was created for ${writingTask.cefr_level}, so a ${currentCefr} draft won't count as answering it. Choose “New Writing Task” to get one for ${currentCefr}.`;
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
        btn.className = selected
          ? "cefr-btn px-2 py-1 rounded-md transition bg-white text-zinc-900 shadow-sm"
          : "cefr-btn px-2 py-1 rounded-md transition text-zinc-600 hover:text-zinc-900";
        btn.setAttribute('aria-pressed', String(selected));
      });
      document.getElementById('levelStatus').textContent = `Level ${validLevel} · feedback & new Writing Tasks`;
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
      document.getElementById('ledgerDrawer').classList.toggle('hidden', !open);
      document.getElementById('accountBtn').setAttribute('aria-expanded', String(open));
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
      isRevision = false;
      draftId = null;
      currentConfirmedHypotheses = [];
      window._lastCards = [];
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
      saveStudioState();
      document.getElementById('draftInput').focus();
    }

    async function fetchWeaknesses() {
      const lang = currentLanguage;
      const ledgerBadges = document.getElementById('ledgerBadges');

      try {
        const res = await api(`/ai/weaknesses?language=${encodeURIComponent(lang)}`);
        const codes = await readJson(res);
        if (!res.ok) throw new Error(errorMessage(codes, "Couldn't load your Error Ledger."));
        if (lang !== currentLanguage) return;
        if (!codes.length) {
          ledgerBadges.innerHTML = `<span>No recorded ${lang.toUpperCase()} errors yet</span>`;
          return;
        }
        ledgerBadges.innerHTML = codes.map(code => {
          const meta = TAXONOMY_DESCRIPTIONS[code] || { name: code };
          return `<span class="code-badge" title="${escapeHtml(meta.name)}">${escapeHtml(code)}</span>`;
        }).join('');
      } catch (err) {
        if (err instanceof SessionExpired) return;
        ledgerBadges.innerHTML = `<span class="inline-error">${escapeHtml(err.message)}</span>`;
      }
    }

    function renderWritingTask(task) {
      const promptBox = document.getElementById('promptBox');
      const promptText = document.getElementById('promptText');
      document.getElementById('taskError').classList.add('hidden');
      if (!task) {
        promptText.textContent = '';
        renderTaskDetails([], []);
        document.getElementById('promptLevelNote').classList.add('hidden');
        promptBox.classList.add('hidden');
        return;
      }
      setEmphasisedText(promptText, task.scenario, task.language);
      renderTaskDetails(task.requirements || [], task.word_bank || [], task.language);
      promptBox.classList.remove('hidden');
      updatePromptLevelNote();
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
          body: { target_level: level, language: lang, length: taskLength },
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
          scenario: data.scenario,
          requirements: data.requirements || [],
          word_bank: data.word_bank || []
        };
        renderWritingTask(writingTask);
        document.getElementById('draftInput').value = '';
        draftCompleted = false;
        setExamplesOpen(false);
        resetDraftAttempt();
        updateExamplesVisibility();
        saveStudioState();
        announce(`New Writing Task: ${promptText.textContent}`);
      } catch (err) {
        if (err instanceof SessionExpired) return;
        taskError.textContent = friendlyError(err);
        taskError.classList.remove('hidden');
        promptBox.classList.remove('hidden');
        announce(taskError.textContent);
      } finally {
        btn.disabled = false;
        spinner.classList.add('hidden');
        btnText.textContent = "New Writing Task";
      }
    }

    function renderTaskDetails(requirements, wordBank, lang) {
      const list = document.getElementById('taskRequirementList');
      list.replaceChildren(...requirements.map(req => {
        const item = document.createElement('li');
        item.className = 'requirement';
        const box = document.createElement('span');
        box.className = 'requirement-box';
        box.setAttribute('aria-hidden', 'true');
        const body = document.createElement('span');
        setEmphasisedText(body, req.text, lang);
        const pattern = document.createElement('span');
        pattern.className = 'requirement-pattern';
        pattern.textContent = (TAXONOMY_DESCRIPTIONS[req.pattern_code] || { name: req.pattern_code }).name;
        body.appendChild(pattern);
        item.append(box, body);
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
      document.getElementById('taskWordBank').classList.toggle('hidden', !wordBank.length);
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
      const name = taskLength[0].toUpperCase() + taskLength.slice(1);
      document.getElementById('lengthHint').textContent = `Next task: ${name}, ${TASK_LENGTH_SENTENCES[taskLength]} sentences`;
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
      saveStudioState();
      input.focus();
    }

    function focusCardQuote(idx) {
      if (analyzing) return;
      if (window._lastCards && window._lastCards[idx]) {
        focusQuoteInDraft(window._lastCards[idx].quote);
      }
    }

    function focusQuoteInDraft(quote) {
      const textarea = document.getElementById('draftInput');
      textarea.focus();
      const idx = textarea.value.indexOf(quote);
      if (idx !== -1) {
        textarea.setSelectionRange(idx, idx + quote.length);
      }
    }

    function renderConfirmedHypotheses(hypotheses, lang) {
      const confirmedBanner = document.getElementById('confirmedBanner');
      currentConfirmedHypotheses = Array.isArray(hypotheses) ? hypotheses : [];
      if (currentConfirmedHypotheses.length > 0) {
        const pills = currentConfirmedHypotheses.map(
          h => `<code lang="${escapeHtml(lang)}" class="hypothesis-pill learner-text">&#10003; ${escapeHtml(h)}</code>`
        ).join(' ');
        confirmedBanner.innerHTML = `Confirmed correct: ${pills}`;
        confirmedBanner.classList.remove('hidden');
      } else {
        confirmedBanner.innerHTML = '';
        confirmedBanner.classList.add('hidden');
      }
      return confirmedBanner.classList.contains('hidden') ? '' : confirmedBanner.textContent;
    }

    function renderCards(cards, lang) {
      const resultsSection = document.getElementById('resultsSection');
      const cardsContainer = document.getElementById('cardsContainer');
      const cardCount = document.getElementById('cardCount');
      cardsContainer.innerHTML = '';
      cardCount.textContent = `${cards.length} ${cards.length === 1 ? 'issue' : 'issues'} found`;
      resultsSection.classList.remove('hidden');
      window._lastCards = cards;
      const draftLang = escapeHtml(lang);

      cards.forEach((card, idx) => {
        const meta = TAXONOMY_DESCRIPTIONS[card.pattern_code] || { name: card.pattern_code, cefr: "?", summary: "" };
        const cardEl = document.createElement('div');
        cardEl.className = "card space-y-3.5";

        cardEl.innerHTML = `
          <div class="space-y-1">
            <div class="flex items-center justify-between gap-3">
              <span class="card-sentence">Sentence ${card.sentence_index + 1}</span>
              <button
                type="button"
                onclick="focusCardQuote(${idx})"
                class="card-tool shrink-0 -mr-2.5"
              >
                Highlight in text
              </button>
            </div>
            <div class="card-quote">
              &ldquo;<span class="error-underline learner-text" lang="${draftLang}">${escapeHtml(card.quote)}</span>&rdquo;
            </div>
          </div>

          <div id="rung3-${idx}" data-rung tabindex="-1" role="group" aria-label="Grammar category" class="hidden-rung rung-category space-y-2">
            <div class="flex items-center justify-between gap-2 flex-wrap">
              <div class="flex items-center gap-2 min-w-0 flex-wrap">
                <span class="code-badge">${escapeHtml(card.pattern_code)}</span>
                <span class="text-sm font-medium text-notebook-ink">${escapeHtml(meta.name)}</span>
              </div>
              <button
                type="button"
                id="btnRung4-${idx}"
                onclick="revealRung(${idx}, 4)"
                aria-controls="rung4-${idx}"
                class="rung-reveal px-2.5 py-1"
              >
                Show Explanation &rarr;
              </button>
            </div>
            <p class="text-xs text-lichen-grey">${escapeHtml(meta.summary)}</p>
          </div>

          <div id="rung4-${idx}" data-rung tabindex="-1" role="group" aria-label="Explanation" class="hidden-rung rung-explanation space-y-2">
            <div class="flex items-center justify-between gap-2">
              <span class="rung-label">Explanation</span>
              <button
                type="button"
                id="btnRung5-${idx}"
                onclick="revealRung(${idx}, 5)"
                aria-controls="rung5-${idx}"
                class="rung-answer-link aria-busy:opacity-60 aria-busy:cursor-progress"
              >
                Show Answer &rarr;
              </button>
            </div>
            <p class="text-sm text-notebook-ink leading-relaxed">${escapeHtml(card.explanation)}</p>
            <p id="rung5Error-${idx}" class="hidden inline-error"></p>
          </div>

          <div id="rung5-${idx}" data-rung tabindex="-1" role="group" aria-label="Correction" class="hidden-rung rung-correction flex flex-wrap items-center justify-between gap-2">
            <span class="rung-label shrink-0">Correction</span>
            <span id="correction-${idx}" lang="${draftLang}" class="rung-correction-text learner-text min-w-0 font-mono text-sm font-medium"></span>
          </div>

          <div id="initialBtnBox-${idx}" class="pt-1">
            <button
              type="button"
              onclick="revealRung(${idx}, 3)"
              aria-controls="rung3-${idx}"
              class="rung-reveal px-3 py-1.5"
            >
              Show Grammar Category &rarr;
            </button>
          </div>
        `;

        cardsContainer.appendChild(cardEl);
      });
    }

    async function analyzeDraft() {
      if (analyzing) return;
      const input = document.getElementById('draftInput');
      const text = input.value.trim();
      if (!text) {
        showNotice('Write something in the box first, then check it.', 'info');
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
      const epoch = draftEpoch;
      const wasRevision = draftId !== null;
      const controller = new AbortController();
      analyzeController = controller;

      analyzing = true;
      btn.disabled = true;
      btnText.textContent = "Checking...";
      spinner.classList.remove('hidden');
      statusIndicator.classList.remove('hidden');
      notice.classList.add('hidden');
      if (wasRevision) {
        resultsSection.classList.add('is-checking');
        resultsSection.setAttribute('aria-busy', 'true');
        confirmedBanner.classList.add('is-checking');
      } else {
        confirmedBanner.classList.add('hidden');
        resultsSection.classList.add('hidden');
        cardsContainer.innerHTML = '';
      }
      announce(document.getElementById('statusText').textContent);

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
            isRevision = false;
            draftId = null;
            currentConfirmedHypotheses = [];
            window._lastCards = [];
            resultsSection.classList.add('hidden');
            cardsContainer.innerHTML = '';
            confirmedBanner.classList.add('hidden');
            confirmedBanner.innerHTML = '';
            updateExamplesVisibility();
            saveStudioState();
            throw new Error('This Draft is already Completed or has expired, so your next check starts a new Draft.');
          }
          if (!wasRevision && data && data.field === 'writing_task_id') {
            clearWritingTask();
            saveStudioState();
            throw new Error('That Writing Task is no longer available. Check your text again to submit it on its own, or choose New Writing Task.');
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
          notice.className = "notice notice-success";
          notice.innerHTML = isRevision
            ? `<strong>All fixed in Revision ${attemptNumber - 1}!</strong> Great job correcting your draft.`
            : `<strong>Looks great!</strong> No grammar errors found.`;
          announce([notice.textContent, confirmedText].filter(Boolean).join(' '));
          attemptNumber = 1;
          isRevision = false;
          draftId = null;
          draftCompleted = true;
          window._lastCards = [];
          updateAttemptUI();
          updateExamplesVisibility();
          saveStudioState();
          return;
        }

        draftId = data.draft_id;
        attemptNumber += 1;
        isRevision = true;
        draftCompleted = false;
        updateAttemptUI();
        renderCards(data.cards, lang);
        updateExamplesVisibility();
        saveStudioState();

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
      if (rungNumber === 5) {
        const card = window._lastCards && window._lastCards[cardIdx];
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
              ? "This Card belongs to an earlier Submission, so its Correction can't be shown. Check your text again for current Cards."
              : statusMessage(res.status, data, SERVER_MESSAGE));
          }
          if (epoch !== draftEpoch) return;
          target.textContent = data.correction;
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
      } else if (rungNumber === 4) {
        const btn4 = document.getElementById(`btnRung4-${cardIdx}`);
        if (btn4) btn4.classList.add('hidden');
      } else if (rungNumber === 5) {
        const btn5 = document.getElementById(`btnRung5-${cardIdx}`);
        if (btn5) btn5.classList.add('hidden');
      }
      rungEl.focus();
    }

    let savedTaskLength = null;
    try { savedTaskLength = localStorage.getItem(TASK_LENGTH_KEY); } catch (_) {}
    selectTaskLength(savedTaskLength);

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
