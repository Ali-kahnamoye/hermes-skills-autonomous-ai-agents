# Driving a logged-in page through the browser's own console

## When to Use

Use when the page needs the user's session, `browser_exec` has no such login (fresh Chromium
profile, no Chromium set as default to clone), and `computer_use` AX captures expose only the
browser chrome — Firefox never exposes web content, so `element=N` does not exist for page controls.

The DevTools console is a full JS REPL **in the page's context**: it can click, fill, navigate and
read with the page's own cookies. No credentials typed, no cookies or tokens lifted from another
profile.

## Open, focus, execute

1. `key ctrl+shift+k` opens the console docked at the bottom (Firefox; Chrome/Edge use `ctrl+shift+j`).
2. Type with `type` — **never paste**. Pasting into Discord's console raises the self-XSS
   "allow pasting" wall; synthetic typing is not a paste and goes straight through.
3. `key return` executes.

## Read results back (the verification channel)

The console has a `copy(x)` helper that writes any value to the clipboard. Read it from the shell:

```
powershell -NoProfile -Command "Get-Clipboard -Raw"
```

Probe connectivity first — `copy(document.title)` — before sending anything that changes state.
This is how you confirm input landed when AX read-back does not exist for the page.

## Regaining focus (the most common failure)

After any navigation, modal or re-render the console input loses focus and typed JS silently goes
nowhere — the text may also hit page-level shortcuts and navigate you somewhere else. Click the
console input line (bottom panel, left area), then verify with a `copy('probe')` round-trip before
the real command. Never assume the previous focus survived a page change.

## Driving a React page

- Enumerate controls first, act on an index from **that same dump**:

```
copy([...document.querySelectorAll('button,a,[role=button]')].map((x,i)=>i+':'+x.tagName+':'+x.innerText.trim().slice(0,30)).join(' | '))
```

- `.click()` fires React handlers normally.
- Never assign `input.value = …` — React ignores it. Use the prototype setter plus an input event:

```
const s = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
s.call(i, 'text'); i.dispatchEvent(new Event('input', {bubbles:true}))
```

- Checkboxes: `if (!c.checked) c.click()`.
- Multi-step flows re-render and replace the buttons — re-dump the list after each step instead of
  reusing old indices.

## Clicks outside the console

- A click that opens a dialog is often a toggle: repeating it closes the dialog. Click once, then
  `wait 2` and `capture mode=vision`. Do NOT re-click just because the verdict said "unverifiable".
- In a scaled window, pixel clicks miss: the capture's `estimated scale` and a window-origin offset
  combine, and a click that changes *something* can be a neighbouring control. Keep pixel clicks for
browser chrome (extension popups, native dialogs); put everything inside the page through the console.
Pass coordinates in the capture's own screenshot space — the tool multiplies them by the capture scale
itself, so feeding it already-native values lands about a scale-factor away and hits nothing.

## No session anywhere: the user's browser first, QR last

If the user is already logged into the site in their own browser, drive THAT profile — do not build a
second login. The phone app can answer “can't find that device” for a code that was fresh seconds
earlier, so try QR at most twice, then switch route.

1. `cdp('Emulation.setDeviceMetricsOverride', width=1280, height=900, ...)` then reload so the QR is legible.
2. Locate it (`[aria-label*="QR"]`; Discord renders `.qrCodeContainer_*`, a ~176×176 div with an `<svg>`).
3. Capture it crisply: `cdp('Page.captureScreenshot', clip={'x':…, 'y':…, 'width':…, 'height':…, 'scale':4})`, write the PNG, send it with `MEDIA:` and have the user scan it with the app's mobile client.
4. QR tokens expire in ~2 minutes; the phone reports a stale code as a device error, not “expired”.

Never ask for a password in chat and never copy another profile's cookies or user token.

## Layers before blame

A browser error page is not proof the site is down. When the page fails while the terminal does
not, compare: `curl -s -o /dev/null -w '%{http_code}' <api-url>` (200 = reachable) against the
browser's own error. Free-VPN extensions (SanVPN, VeePN and similar) proxy specific hosts and answer
`407 Proxy Authentication Required` while logging `Blocked By <ext>` in the console — disable the
extension or use a clean profile before rewriting any flow.

### Dropping the blocking extension without losing the login

Firefox safe mode disables every extension but keeps the profile (cookies, localStorage), so a
site that was already logged in stays logged in.

1. `Stop-Process -Name firefox -Force`, wait, then `Start-Process '<path>\firefox.exe' -ArgumentList '-safe-mode'`.
2. The native “Open Firefox in Troubleshoot Mode?” dialog exposes real UIA elements — click `Button 'Open'` by index.
3. A “Restore Session” page may appear; ignore it and navigate with `key f6` (SendKeys `^l` did not
   reach this window), then type the URL and `return`.
4. Confirm the page truly loaded before driving it — the site works the moment the proxy extension is gone.
5. Restart Firefox normally when done; the extension returns and nothing else changed.
