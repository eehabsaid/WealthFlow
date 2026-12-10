"""WealthFlow QA Module - Settings > AI Advisor > Provider = "Local model (PyTorch)" (the ai/local_server provider).

Real browser, real settings API (no model server needed: how the provider talks to the server is covered by the Django tests):
  1. The provider list offers "Local model (PyTorch)"; choosing it shows the server URL and optional key fields and keeps the model box.
  2. URL, model name and key are saved; the API returns them (the key masked) and they survive a reload.
  3. Switching to Ollama and saving keeps the local values; switching back to Local shows them again.
  4. The connection test reports a clear failure for a server that is not running (nothing listens on the port used).
Every setting it changes is restored at the end.
"""

from tests.modules.e2e_settings import AI_ENGINE_PINS, fresh_state, pinned
from tests.modules.settings.common import open_ai_section

SETTINGS_URL = "/api/settings/ai/"
TEST_URL = "/api/settings/ai/test-connection/"
KEYS = ["ai_local_url", "ai_local_model", "ai_local_api_key"]
_FETCH = """async ([url]) => { const res = await fetch(url); let data = null; try { data = await res.json(); } catch (e) {}
  return {status: res.status, data}; }"""
_POST = """async ([url, body]) => { const csrf = (document.cookie.match(/csrftoken=([^;]+)/) || [])[1] || '';
  const res = await fetch(url, {method: 'POST', headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf}, body: JSON.stringify(body)});
  let data = null; try { data = await res.json(); } catch (e) {}
  return {status: res.status, data}; }"""


def _step(reporter, screenshot_logger, page, name, ok, detail, shot_name):
    shot = screenshot_logger.capture(page, "settings", shot_name, "none", "view", "ok" if ok else "fail")
    reporter.add_step(name, "WealthFlow AI", "PASS" if ok else "FAIL", detail, screenshot_path=shot)


def _save(page):
    with page.expect_response(lambda r: SETTINGS_URL in r.url and r.request.method == "POST", timeout=15000):
        page.click("#aiSaveBtn")
    page.wait_for_timeout(600)


def _open(page, context):
    context.goto_route("#settings-aiadvisor")
    open_ai_section(page, "provider")
    page.wait_for_selector("#aiProviderSelect", timeout=20000)


def _data(page):
    return page.evaluate(_FETCH, [SETTINGS_URL])["data"]


def _run(context, reporter, screenshot_logger):
    page = context.page
    context.goto_route("#settings-aiadvisor")
    page.reload()
    _open(page, context)
    options = page.eval_on_selector_all("#aiProviderSelect option", "els => els.map(e => e.value)")
    page.select_option("#aiProviderSelect", "local")
    page.wait_for_selector("#ai_local_url", timeout=10000)
    fields = [page.locator("#ai_local_url").count(), page.locator("#ai_local_api_key").count(), page.locator("#aiModelInput").count()]
    _step(reporter, screenshot_logger, page, "Local provider: offered, shows URL, key and model fields", "local" in options and fields == [1, 1, 1],
          f"options={options!r}, url/key/model fields={fields!r}", "ai_local_fields")

    page.fill("#ai_local_url", "http://127.0.0.1:8765/v1")
    page.fill("#aiModelInput", "wealthflow-local")
    page.fill("#ai_local_api_key", "e2e-secret-1234")
    _save(page)
    data = _data(page)
    page.reload()
    _open(page, context)
    after = (page.input_value("#aiProviderSelect"), page.input_value("#ai_local_url"), page.input_value("#aiModelInput"))
    saved = (data.get("ai_local_url"), data.get("ai_local_model"), data.get("ai_local_api_key"))
    ok = saved == ("http://127.0.0.1:8765/v1", "wealthflow-local", "••••1234") and after == ("local", "http://127.0.0.1:8765/v1", "wealthflow-local")
    _step(reporter, screenshot_logger, page, "Local provider: URL, model and masked key are saved and survive a reload", ok,
          f"api={saved!r}, form after reload={after!r}", "ai_local_saved")

    page.select_option("#aiProviderSelect", "ollama")
    _save(page)
    data = _data(page)
    page.select_option("#aiProviderSelect", "local")
    back = (page.input_value("#ai_local_url"), page.input_value("#aiModelInput"))
    ok = data.get("ai_provider") == "ollama" and data.get("ai_local_model") == "wealthflow-local" and back == ("http://127.0.0.1:8765/v1", "wealthflow-local")
    _step(reporter, screenshot_logger, page, "Local provider: switching to Ollama and back keeps the local settings", ok,
          f"provider after switch={data.get('ai_provider')!r}, local values shown again={back!r}", "ai_local_switch")

    result = page.evaluate(_POST, [TEST_URL, {"provider": "local", "base_url": "http://127.0.0.1:1/v1", "model": "wealthflow-local"}])
    body = result["data"] or {}
    _step(reporter, screenshot_logger, page, "Local provider: connection test says a stopped server is not reachable",
          result["status"] == 400 and body.get("reachable") is False and "refused" in str(body.get("error", "")).lower(), f"status={result['status']}, answer={str(body)[:160]!r}", "ai_local_test")


def test_ai_local_provider(context, reporter, screenshot_logger):
    try:
        with pinned({**AI_ENGINE_PINS}), fresh_state(KEYS):
            _run(context, reporter, screenshot_logger)
    except Exception as ex:
        shot = screenshot_logger.capture(context.page, "settings", "ai_local_error", "none", "fail", "fail")
        reporter.add_step("Local model provider setting", "WealthFlow AI", "FAIL", f"Exception: {ex}", screenshot_path=shot)
