# Task 20261112-091342-explain-how-company-py-differs
Goal: Explain how company.py differs from a personal owner account in the data model.
Status: ANSWERED

## Answer (no file changes were made)
The data model distinguishes a company from a personal owner account in several ways:

1. **Ownership vs. entity**: A personal account is the Django `User` (AUTH_USER_MODEL). Every user-owned row carries an `owner` FK to that user (see the tenancy skill). A `Company` (`core/models/company.py`) is *not* the owner — it is a row owned BY a user: it has its own `owner` FK (`related_name="companies"`, nullable), so one user can have multiple companies. A personal owner account is the principal; a company is a tenant-scoped entity sitting under it.

2. **Scope of data**: Personal-level data (expenses, balance entries, banks, currencies) attaches directly to the user via `owner`. Company-level data attaches to the `Company` row instead: `SalaryEntry` and `PerDiem` in `core/models/salary.py` have a `company` FK (unique per company+year+month) and no direct `owner` field. They inherit tenancy through the parent (`company__owner`), exactly the child-ownership pattern from the security skill.

3. **Company-specific payroll fields**: The `Company` model carries payroll configuration that a personal account does not have — `current_salary_amount`/`current_salary_currency`, `payment_day` (1–31), `default_bank`, `per_diem_amount`/`per_diem_currency`, `bonus_amount`, `payroll_notes` — plus presentation fields (`display_name`, `group_name`, `color_hex`, `is_active`, `order`) and a `unique_together = ["owner", "name"]` constraint. A personal account has none of this; it is just the user plus their directly-owned rows.

In short: the owner (personal account) is the tenancy root that owns everything; a Company is a user-owned sub-entity that groups payroll/salary data (`SalaryEntry`, `PerDiem`) under it, with ownership enforced indirectly via `company__owner` rather than a direct `owner` FK.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 18364, out 791
