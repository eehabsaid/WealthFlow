"""Demo data for one empty account, shaped like an existing account.

Modules (200-line rule):
  scrub.py   - fake names and safe text, money scaling
  cloner.py  - generic row copier with foreign key remapping
  copy_money.py  - banks, employers, balances, certificates, expenses
  copy_wealth.py - assets, goals, planning, reminders, documents, photos
  chats.py   - AI chats answered from the copied data
  extras.py  - a few records for pages the source account leaves empty
  context.py - API client used by extras.py
  runner.py  - order of execution, one database transaction
"""

from core.services.demo_data.context import DemoDataError
from core.services.demo_data.runner import seed_demo_data

__all__ = ["DemoDataError", "seed_demo_data"]
