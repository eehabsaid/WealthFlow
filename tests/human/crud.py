"""Create, re-open, edit and delete a record by hand, confirming the database after each step.

The text typed contains quotes and angle brackets on purpose: real names do, and a field
that does not escape them silently cuts the value the next time it is edited and saved.
"""

from playwright.sync_api import Error as PlaywrightError

from tests.human.store import rows, scalar

AWKWARD = 'QA "Quoted" <b>Co</b> & Sons'


def _newest(spec):
    return scalar(f"SELECT max(id) FROM {spec['table']}") or 0


def _value(spec, column, record_id):
    return scalar(f"SELECT {column} FROM {spec['table']} WHERE id=?", (record_id,))


def _open(session, spec, record_id=None):
    page, human = session.human.page, session.human
    spec["go"](session)  # saving may redraw the page on another tab; a person navigates back
    if record_id is None:
        selector = f"#main-content [onclick^=\"{spec['opener']}(null\"], #main-content [onclick=\"{spec['opener']}()\"]"
    else:
        key = '{"id":%d,' % record_id if spec.get("json_opener") else f"{record_id})"
        selector = f"#main-content [onclick^='{spec['opener']}({key}']"
    opener = page.locator(selector)
    if record_id is None and not opener.count():
        opener = page.locator("#addEntryBtn")  # the page's Add button lives in the top bar
    human.reveal(opener.first)
    human.click(opener.first)
    page.locator(".modal.show").wait_for()


def _save(session, spec):
    page = session.human.page
    session.human.click(page.locator(f".modal.show [onclick^=\"{spec['saver']}(\"]").first)
    page.locator(".modal.show").wait_for(state="hidden")
    session.human.settle()


def _fill(session, spec, text):
    for selector, option_text in spec.get("picks", []):
        session.human.pick_text(selector, option_text)
    for selector, value in spec.get("fills", []):
        session.human.type(selector, value)
    for selector, _column in spec["texts"]:
        session.human.type(selector, text)


def _expect_text(session, spec, record_id, text, step):
    """Database, then the edit window, must both hold exactly what was typed."""
    problems = [f"{step}: database {col} is {_value(spec, col, record_id)!r}" for _s, col in spec["texts"]
                if _value(spec, col, record_id) != text]
    _open(session, spec, record_id)
    for selector, _column in spec["texts"]:
        shown = session.human.page.locator(selector).input_value()
        if shown != text:
            problems.append(f"{step}: edit window shows {selector} as {shown!r}, typed {text!r}")
    return problems


def run_crud(session, name, spec):
    label = f"CRUD {name}"
    try:
        before = _newest(spec)
        _open(session, spec)
        session.human.close_dialog()
        cancelled = [] if _newest(spec) == before else ["Cancel still created a record"]
        _open(session, spec)
        _fill(session, spec, AWKWARD)
        _save(session, spec)
        record_id = _newest(spec)
        if record_id <= before:
            session.record(label, cancelled + ["nothing was saved"] + session.monitor.drain())
            return
        problems = cancelled + _expect_text(session, spec, record_id, AWKWARD, "create")
        edited = f"{AWKWARD} v2"
        for selector, _column in spec["texts"]:
            session.human.type(selector, edited)
        _save(session, spec)
        problems += _expect_text(session, spec, record_id, edited, "update")
        session.human.close_dialog()
        spec["go"](session)
        # A long list folds its extra rows; a person presses "show all rows" before reading it,
        # and waits for the list to arrive before judging it empty.
        session.human.expand_collapsed_tables()
        listed = False
        for _ in range(20):
            if AWKWARD in session.human.page.locator("#main-content").inner_text():
                listed = True
                break
            session.human.page.wait_for_timeout(250)
        if not listed and spec.get("listed", True):
            problems.append("the list does not show the text as typed")
        remove = f"#main-content [onclick^='{spec['deleter']}({record_id})'], #main-content [onclick^='{spec['deleter']}({record_id},']"
        session.human.reveal(session.human.page.locator(remove).first)
        session.human.click(session.human.page.locator(remove).first)
        session.human.settle(900)
        if rows(f"SELECT 1 FROM {spec['table']} WHERE id=?", (record_id,)):
            problems.append("record is still in the database after Delete")
        session.record(label, problems + session.monitor.drain())
    except PlaywrightError as exc:
        session.record(label, [" / ".join(str(exc).splitlines()[:8])[:900]] + session.monitor.drain())
        session.recover()
