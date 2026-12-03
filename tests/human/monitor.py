"""Collects everything that would be wrong in front of a user."""

# Third-party hosts a sandbox or offline machine cannot reach. Only their network
# noise is ignored; nothing served by WealthFlow itself is ever filtered.
EXTERNAL_NOISE = ("tile.openstreetmap.org", "fonts.googleapis.com", "fonts.gstatic.com")


class Monitor:
    def __init__(self, page, base_url):
        self.base_url = base_url
        self.problems = []
        page.on("console", self._console)
        page.on("pageerror", lambda err: self.problems.append(f"script error: {err.message}"))
        page.on("response", self._response)
        page.on("dialog", lambda dialog: dialog.accept())  # a person pressing OK

    def _console(self, msg):
        where = (msg.location or {}).get("url", "")
        if msg.type != "error" or any(h in where or h in msg.text for h in EXTERNAL_NOISE):
            return
        if "Failed to load resource" in msg.text:
            return  # reported with its URL and status by _response
        self.problems.append(f"console: {msg.text[:200]}")

    def _response(self, response):
        if response.status >= 400 and response.url.startswith(self.base_url):
            self.problems.append(f"HTTP {response.status} {response.url[len(self.base_url):]}")

    def drain(self):
        found, self.problems = self.problems, []
        return list(dict.fromkeys(found))
