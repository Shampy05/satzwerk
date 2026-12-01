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
  <style>
    :root {
      color-scheme: light;
      --fg: #1c1915;
      --muted: #5d5347;
      --bg: #e6dcc6;
      --card: #faf5e8;
      --wash: #efe6d3;
      --line: #2a241e;
      --accent: #1e425e;
      --accent-deep: #132d42;
      --bad: #791e13;
      --good: #144a29;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      padding: 16px;
      border-top: 4px solid var(--fg);
      font: 15px/1.55 -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
      color: var(--fg);
      background-color: var(--bg);
      background-image: radial-gradient(rgba(28, 25, 21, 0.11) 1px, transparent 0);
      background-size: 20px 20px;
    }
    main {
      width: 100%;
      max-width: 400px;
      background: var(--card);
      border: 2px solid var(--fg);
      border-radius: 3px;
      box-shadow: 5px 5px 0 0 var(--wash), 5px 5px 0 2px var(--fg);
      padding: 28px 26px 24px;
    }
    h1 { margin: 0 0 4px; font-family: Georgia, 'Times New Roman', serif; font-size: 1.5rem; font-weight: 700; letter-spacing: -.015em; }
    p { margin: 0 0 18px; color: var(--muted); font-family: ui-monospace, 'Courier New', monospace; font-size: 0.8rem; letter-spacing: .06em; text-transform: uppercase; }
    label { display: block; margin: 14px 0 6px; font-family: ui-monospace, 'Courier New', monospace; font-weight: 600; font-size: 0.75rem; letter-spacing: .05em; text-transform: uppercase; color: #3c352d; }
    input {
      width: 100%;
      height: 44px;
      padding: 0 12px;
      font: 16px/1.4 inherit;
      color: inherit;
      background: var(--wash);
      border: 1.5px solid #3c352d;
      border-radius: 3px;
    }
    input:focus { outline: none; border-color: var(--accent); background: var(--card); box-shadow: inset 3px 0 0 0 var(--accent); }
    button {
      width: 100%;
      min-height: 44px;
      margin-top: 22px;
      padding: 10px 14px;
      font: 500 0.85rem/1.2 ui-monospace, 'Courier New', monospace;
      letter-spacing: .02em;
      color: var(--card);
      background: var(--accent);
      border: 1.5px solid var(--fg);
      border-radius: 3px;
      box-shadow: 3px 3px 0 0 var(--fg);
      cursor: pointer;
    }
    button:hover:not(:disabled) { background: var(--accent-deep); }
    button:active:not(:disabled) { transform: translate(2px, 2px); box-shadow: 1px 1px 0 0 var(--fg); }
    button:disabled { opacity: 0.65; cursor: default; }
    #status { margin: 16px 0 0; min-height: 1.5em; font-family: inherit; font-size: 0.9rem; letter-spacing: 0; text-transform: none; }
    #status.bad { color: var(--bad); }
    #status.good { color: var(--good); }
  </style>
</head>
<body>
  <main>
    <h1>Choose a new password</h1>
    <p>Satzwerk</p>
    <form id="form" novalidate>
      <label for="password">New password</label>
      <input id="password" type="password" autocomplete="new-password" minlength="8" required>
      <label for="confirm">Repeat it</label>
      <input id="confirm" type="password" autocomplete="new-password" minlength="8" required>
      <button id="submit" type="submit">Reset password</button>
    </form>
    <p id="status" role="status"></p>
  </main>
  <script>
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
