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
    :root { color-scheme: light dark; --fg: #1c1917; --muted: #57534e; --bg: #fafaf9; --card: #fff; --line: #d6d3d1; --accent: #1d4ed8; --bad: #b91c1c; --good: #15803d; }
    @media (prefers-color-scheme: dark) {
      :root { --fg: #f5f5f4; --muted: #a8a29e; --bg: #1c1917; --card: #292524; --line: #44403c; --accent: #60a5fa; --bad: #f87171; --good: #4ade80; }
    }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 16px;
           font: 16px/1.5 system-ui, sans-serif; color: var(--fg); background: var(--bg); }
    main { width: 100%; max-width: 380px; background: var(--card); border: 1px solid var(--line);
           border-radius: 12px; padding: 24px; }
    h1 { margin: 0 0 4px; font-size: 1.25rem; }
    p { margin: 0 0 16px; color: var(--muted); }
    label { display: block; margin: 12px 0 4px; font-weight: 600; font-size: 0.9rem; }
    input { width: 100%; padding: 10px 12px; font: inherit; color: inherit; background: transparent;
            border: 1px solid var(--line); border-radius: 8px; }
    button { width: 100%; margin-top: 20px; padding: 10px; font: inherit; font-weight: 600;
             color: #fff; background: var(--accent); border: 0; border-radius: 8px; cursor: pointer; }
    button:disabled { opacity: 0.6; cursor: default; }
    #status { margin: 16px 0 0; min-height: 1.5em; }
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
