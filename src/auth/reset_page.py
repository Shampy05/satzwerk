"""The password-reset page that emailed links open (D32).

Served by the API, so it is same-origin with `POST /auth/reset-password` and
needs no CORS. The token arrives in the URL, so the page loads nothing from a
third party and drops the token from the address bar once read.
"""

RESET_PASSWORD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="referrer" content="no-referrer">
  <title>Reset password · Satzwerk</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cstyle%3E.bg%7Bfill:%231c1915%7D.fg%7Bfill:%23faf5e8%7D.ring%7Bstroke:%23faf5e8%7D@media(prefers-color-scheme:dark)%7B.bg%7Bfill:%23efe7d6%7D.fg%7Bfill:%231b1814%7D.ring%7Bstroke:%231b1814%7D%7D%3C/style%3E%3Crect width='64' height='64' rx='6' class='bg'/%3E%3Crect x='6' y='6' width='52' height='52' rx='2' fill='none' stroke-width='4' class='ring'/%3E%3Ctext x='32' y='45' text-anchor='middle' font-family='Georgia,serif' font-size='40' font-weight='700' class='fg'%3ES%3C/text%3E%3C/svg%3E">
  <script>
    (function () {
      try {
        var saved = localStorage.getItem("satzwerk.theme");
        var dark = saved === "dark" || (!saved && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
        document.documentElement.dataset.theme = dark ? "dark" : "light";
      } catch (_) {}
    })();
  </script>
  <style>
    :root {
      color-scheme: light;
      --fg: #1c1915;
      --bark: #3c352d;
      --muted: #5d5347;
      --bg: #e6dcc6;
      --card: #faf5e8;
      --wash: #efe6d3;
      --frame: #1c1915;
      --shadow: #1c1915;
      --dot: rgba(28, 25, 21, 0.11);
      --accent: #1e425e;
      --accent-deep: #132d42;
      --on-accent: #faf5e8;
      --focus: #2b6ea3;
      --bad: #791e13;
      --good: #144a29;
    }
    :root[data-theme="dark"] {
      color-scheme: dark;
      --fg: #efe7d6;
      --bark: #cdc2ae;
      --muted: #a69a85;
      --bg: #141210;
      --card: #1e1b17;
      --wash: #27231d;
      --frame: #6b5f4e;
      --shadow: #090807;
      --dot: rgba(235, 224, 200, 0.08);
      --accent: #7bb3db;
      --accent-deep: #98c7e8;
      --on-accent: #13110e;
      --focus: #9ed0f2;
      --bad: #f4a397;
      --good: #88d4a0;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      padding: 16px;
      border-top: 4px solid var(--frame);
      font: 15px/1.55 -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
      color: var(--fg);
      background-color: var(--bg);
      background-image: radial-gradient(var(--dot) 1px, transparent 0);
      background-size: 20px 20px;
    }
    main {
      width: 100%;
      max-width: 400px;
      background: var(--card);
      border: 2px solid var(--frame);
      border-radius: 3px;
      box-shadow: 5px 5px 0 0 var(--wash), 5px 5px 0 2px var(--frame);
      padding: 28px 26px 24px;
    }
    h1 { margin: 0 0 4px; font-family: Georgia, 'Times New Roman', serif; font-size: 1.5rem; font-weight: 700; letter-spacing: -.015em; }
    p { margin: 0 0 18px; color: var(--muted); font-family: ui-monospace, 'Courier New', monospace; font-size: 0.8rem; letter-spacing: .06em; text-transform: uppercase; }
    label { display: block; margin: 14px 0 6px; font-family: ui-monospace, 'Courier New', monospace; font-weight: 600; font-size: 0.75rem; letter-spacing: .05em; text-transform: uppercase; color: var(--bark); }
    .pw-wrap { position: relative; display: flex; align-items: center; }
    input {
      width: 100%;
      height: 44px;
      padding: 0 64px 0 12px;
      font: 16px/1.4 inherit;
      color: inherit;
      background: var(--wash);
      border: 1.5px solid var(--bark);
      border-radius: 3px;
    }
    input:focus { outline: none; border-color: var(--accent); background: var(--card); box-shadow: inset 3px 0 0 0 var(--accent); }
    .pw-toggle {
      position: absolute;
      right: 6px;
      min-height: 32px;
      min-width: 50px;
      padding: 0 8px;
      font: 500 0.7rem/1 ui-monospace, 'Courier New', monospace;
      color: var(--bark);
      background: var(--card);
      border: 1px solid var(--frame);
      border-radius: 2px;
      cursor: pointer;
    }
    button[type="submit"] {
      width: 100%;
      min-height: 44px;
      margin-top: 22px;
      padding: 10px 14px;
      font: 500 0.85rem/1.2 ui-monospace, 'Courier New', monospace;
      letter-spacing: .02em;
      color: var(--on-accent);
      background: var(--accent);
      border: 1.5px solid var(--frame);
      border-radius: 3px;
      box-shadow: 3px 3px 0 0 var(--shadow);
      cursor: pointer;
    }
    button[type="submit"]:hover:not(:disabled) { background: var(--accent-deep); }
    button[type="submit"]:active:not(:disabled) { transform: translate(2px, 2px); box-shadow: 1px 1px 0 0 var(--shadow); }
    button[type="submit"]:disabled { opacity: 0.65; cursor: default; }
    #status { margin: 16px 0 0; min-height: 1.5em; font-family: inherit; font-size: 0.9rem; letter-spacing: 0; text-transform: none; }
    #status.bad { color: var(--bad); }
    #status.good { color: var(--good); }
    button:focus-visible, input:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
    }
  </style>
</head>
<body>
  <main>
    <h1>Choose a new password</h1>
    <p>Satzwerk</p>
    <form id="form" novalidate>
      <label for="password">New password</label>
      <div class="pw-wrap">
        <input id="password" type="password" autocomplete="new-password" minlength="8" required>
        <button type="button" class="pw-toggle" data-target="password" aria-pressed="false" aria-controls="password" aria-label="Show password">Show</button>
      </div>
      <label for="confirm">Repeat it</label>
      <div class="pw-wrap">
        <input id="confirm" type="password" autocomplete="new-password" minlength="8" required>
        <button type="button" class="pw-toggle" data-target="confirm" aria-pressed="false" aria-controls="confirm" aria-label="Show password">Show</button>
      </div>
      <button id="submit" type="submit">Reset password</button>
    </form>
    <p id="status" role="status"></p>
  </main>
  <script>
    document.querySelectorAll(".pw-toggle").forEach((btn) => {
      btn.addEventListener("click", () => {
        const input = document.getElementById(btn.dataset.target);
        if (!input) return;
        const show = input.type === "password";
        input.type = show ? "text" : "password";
        btn.textContent = show ? "Hide" : "Show";
        btn.setAttribute("aria-pressed", String(show));
        btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
      });
    });

    const token = new URLSearchParams(location.search).get("token");
    history.replaceState(null, "", location.pathname);

    const form = document.getElementById("form");
    const button = document.getElementById("submit");
    const status = document.getElementById("status");
    const show = (text, kind) => { status.textContent = text; status.className = kind; };

    if (!token) {
      form.hidden = true;
      show("This link is missing its reset token. Request a new one.", "bad");
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const password = document.getElementById("password").value;
      if (password.length < 8) return show("Use at least 8 characters.", "bad");
      if (password !== document.getElementById("confirm").value) return show("The passwords don't match.", "bad");

      button.disabled = true;
      show("", "");
      try {
        const response = await fetch("/auth/reset-password", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ token, new_password: password }),
        });
        const body = await response.json().catch(() => ({}));
        if (response.ok) {
          form.hidden = true;
          show(body.message || "Your password has been reset. You can now log in.", "good");
        } else {
          show(body.message || "That didn't work. Request a new reset link.", "bad");
          button.disabled = false;
        }
      } catch {
        show("Couldn't reach Satzwerk. Check your connection and try again.", "bad");
        button.disabled = false;
      }
    });
  </script>
</body>
</html>
"""
