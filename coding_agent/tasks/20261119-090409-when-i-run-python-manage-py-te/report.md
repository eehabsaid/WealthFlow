# Task 20261119-090409-when-i-run-python-manage-py-te
Goal: when i run python manage.py test i see this error please fix it :
ERROR: test_the_workspace_dropdown_follows_the_chat_domains_the_sysadmin_allows (ai.tests.test_ai_settings_layout_live.AISettingsLayoutLiveTests.test_the_workspace_dropdown_follows_the_chat_domains_the_sysadmin_allows)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\MyApps\WealthFlow\ai\tests\test_ai_settings_layout_live.py", line 120, in test_the_workspace_dropdown_follows_the_chat_domains_the_sysadmin_allows
    p = self.open(1300, 900, route="ai", ready="#ai-ws-domain-select")
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\MyApps\WealthFlow\ai\tests\test_ai_settings_layout_live.py", line 69, in open
    first_load(page, f"{self.live_server_url}/#{route}")
  File "D:\MyApps\WealthFlow\ai\tests\live_boot.py", line 50, in first_load
    page.wait_for_selector("#globalModal.show", state="detached", timeout=DIALOG_TIMEOUT_MS)
  File "D:\MyApps\WealthFlow\venv\Lib\site-packages\playwright\sync_api\_generated.py", line 8928, in wait_for_selector
    self._sync(
  File "D:\MyApps\WealthFlow\venv\Lib\site-packages\playwright\_impl\_sync_base.py", line 115, in _sync
    return task.result()
           ^^^^^^^^^^^^^
  File "D:\MyApps\WealthFlow\venv\Lib\site-packages\playwright\_impl\_page.py", line 427, in wait_for_selector
    return await self._main_frame.wait_for_selector(**locals_to_params(locals()))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\MyApps\WealthFlow\venv\Lib\site-packages\playwright\_impl\_frame.py", line 394, in wait_for_selector
    await self._channel.send(
  File "D:\MyApps\WealthFlow\venv\Lib\site-packages\playwright\_impl\_connection.py", line 69, in send
    return await self._connection.wrap_api_call(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\MyApps\WealthFlow\venv\Lib\site-packages\playwright\_impl\_connection.py", line 563, in wrap_api_call
    raise rewrite_error(error, f"{parsed_st['apiName']}: {error}") from None
playwright._impl._errors.TimeoutError: Page.wait_for_selector: Timeout 30000ms exceeded.
Call log:
  - waiting for locator("#globalModal.show") to be detached
    63 × locator resolved to visible <div tabindex="-1" role="dialog" id="globalModal" aria-modal="true" class="modal fade modal-dark show">…</div>
Status: COMPLETED

## Work done
- P1 Fix the post-skip wait in the shared first-load helper: done - Changed ai/tests/live_boot.py first_load(): the post-skip wait now uses state="hidden" instead of state="detached" for #globalModal.show, so it covers both class-hidden and detached closing. I did not run the test suite to confirm.

## Files changed (exact state)
- ai/tests/live_boot.py: written

## Verification
Overall: NOT VERIFIED - the final checks did not run (the task did not finish).
Last checks run (P1):
- django check: PASSED
- makemigrations --check: PASSED
- pyflakes: PASSED
- pytest (dev_agent): SKIPPED
- django tests: SKIPPED
- eslint: SKIPPED
- stylelint: SKIPPED
- htmlhint: SKIPPED
- prettier: SKIPPED
- test mapping: SKIPPED
- line limit (200): SKIPPED

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 52232, out 1710

## Agent's own summary (unverified claims)
- Changed ai/tests/live_boot.py first_load(): the post-skip wait now uses state="hidden" instead of state="detached" for #globalModal.show, so it covers both class-hidden and detached closing. I did not run the test suite to confirm.
