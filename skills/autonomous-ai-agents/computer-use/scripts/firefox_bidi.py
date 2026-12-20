"""Minimal Firefox WebDriver BiDi client — drives the user's own logged-in profile.

Launch Firefox first:  firefox.exe -safe-mode -remote-debugging-port=9222
See references/firefox-bidi.md for the workflow, protocol surface and pitfalls.
"""
import asyncio
import json
import time

import websockets  # pip: websockets

URL = "ws://127.0.0.1:9222/session"


class BiDi:
    def __init__(self, url=URL):
        self.url = url
        self.ws = None
        self.ctx = None
        self.cid = 0

    async def connect(self):
        self.ws = await websockets.connect(self.url, max_size=None)
        await self.call("session.new", {"capabilities": {}})
        tree = await self.call("browsingContext.getTree", {})
        self.ctx = tree["result"]["contexts"][0]["context"]
        return self.ctx

    async def call(self, method, params=None):
        self.cid += 1
        cid = self.cid
        await self.ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            data = json.loads(await asyncio.wait_for(self.ws.recv(), timeout=60))
            if data.get("id") == cid:
                if data.get("type") == "error":
                    raise RuntimeError(json.dumps(data)[:500])
                return data

    async def nav(self, url):
        return await self.call(
            "browsingContext.navigate",
            {"context": self.ctx, "url": url, "wait": "complete"},
        )

    async def ev(self, expr):
        r = await self.call(
            "script.evaluate",
            {
                "expression": expr,
                "target": {"context": self.ctx},
                "awaitPromise": True,
                "resultOwnership": "none",
            },
        )
        res = r["result"]["result"]
        return None if res.get("type") == "undefined" else res.get("value")

    async def wait_for(self, expr, timeout=30, interval=1.0):
        end = time.time() + timeout
        while time.time() < end:
            try:
                if await self.ev(expr):
                    return True
            except Exception:
                pass
            await asyncio.sleep(interval)
        return False

    async def click_text(self, selector, text):
        """Click the first element matching selector whose innerText contains text."""
        expr = (
            "(() => { const el = [...document.querySelectorAll(%r)]"
            ".find(e => e.innerText.trim().toLowerCase().includes(%r));"
            " if (!el) return false; el.click(); return true; })()"
            % (selector, text.lower())
        )
        return await self.ev(expr)

    async def close(self):
        try:
            await self.call("session.end", {})
        except Exception:
            pass
        try:
            await self.ws.close()
        except Exception:
            pass


async def main():
    b = BiDi()
    try:
        await b.connect()
        await b.nav("https://example.com")
        print(await b.ev("document.title"))
    finally:
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
