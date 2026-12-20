# Firefox WebDriver BiDi — script the user's own logged-in browser

## When to Use

- The page needs the user's session (their real profile is already logged in) and `browser_exec` has
  no such login.
- The DevTools-console bridge is too fragile for the flow: focus is lost on every navigation, typed JS
  lands in the page, pixel coordinates drift with window size.
- The browser is Firefox — BiDi ships inside it. No geckodriver, no Playwright browser build, no
  extra install.

## Launch

1. Close Firefox first (`Stop-Process -Name firefox -Force`). A second launch against the same profile
   only hands the URL to the running instance and silently drops the flag.
2. Start it with the agent port:
   `Start-Process '<path>\firefox.exe' -ArgumentList '-safe-mode','-remote-debugging-port=9222'`.
   `-safe-mode` is optional — add it when an extension proxies or blocks the site
   (see `browser-console-bridge.md` → "Dropping the blocking extension").
3. The Troubleshoot Mode dialog exposes real UIA elements: click `Button 'Open'` by index.
4. Port check: `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9222/session` → **400** means
   the route exists and wants a WebSocket upgrade. `/json/version` and `/json/list` answer **404**:
   Firefox exposes WebDriver BiDi, not CDP's HTTP discovery endpoints — a 404 there is not a dead port.

## Protocol surface you actually need

WebSocket: `ws://127.0.0.1:9222/session`

```
session.new                {capabilities:{}}            → result.sessionId
browsingContext.getTree    {}                            → contexts[0].context (top-level)
browsingContext.navigate   {context, url, wait:"complete"}
script.evaluate            {expression, target:{context},
                            awaitPromise:true, resultOwnership:"none"}  → result.result.value
session.end                {}
```

Each frame is `{"id":N,"method":…,"params":…}`; answers carry the same `id`, with `type:"error"` on
failure. A runnable client is in `scripts/firefox_bidi.py`.

## Pitfalls

- **One session at a time.** A second `session.new` answers `Maximum number of active sessions`. Send
  `session.end` in a `finally` block; when a crashed client already holds the slot, restart Firefox —
  that always clears it.
- **Values are BiDi remote values, not JSON.** Return structures by wrapping the expression in
  `JSON.stringify(...)` and parsing the string; a bare `undefined` comes back as `type:"undefined"`.
- **`awaitPromise:true` is what makes multi-step flows one round-trip** (click → sleep → read).
  Without it an async IIFE returns a Promise object instead of its value.
- **Re-`getTree` after a new tab/window opens**; the context id follows the tab, not the session.
- Same safety line as every browser session: never lift the profile's cookies or user token, and never
  type the user's password or 2FA code — stop and let them do that step in the window.

## Why prefer it over the console bridge

No focus dependency (an `evaluate` runs whichever window is frontmost), no coordinates (click and fill
through the DOM — `element.click()`, React's value-setter + `input` event), and read-back is the return
value instead of a clipboard round-trip. Reach for the console bridge only when the port cannot be
opened (user refuses a restart, or another tool already owns the profile).
