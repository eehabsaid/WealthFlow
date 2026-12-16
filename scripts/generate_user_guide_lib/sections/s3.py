from ..common import _sec

PART = [
    _sec(
        "18",
        "Settings Overview",
        1,
        "The Settings area contains 21 tabs, each managing a distinct domain. Access to each tab is "
        "controlled by your role's permission keys. Five tabs are sysadmin-only and cannot be granted "
        "to any role: Users, Roles, Billing Plans, AI Advisor, and Legal Text.",
        steps=[
            "Click Settings in the sidebar.",
            "The tab bar shows all tabs your role has access to.",
            "Click a tab to load its content into the main panel.",
            "Tabs you do not have permission for are hidden from the tab bar.",
        ],
        notes=[
            "Sysadmin-only tabs (Users, Roles, Billing Plans, AI Advisor, Legal Text) are visible only to users with the is_sysadmin flag.",
            "The Member role includes: Companies, Banks, Currency, Reminders, Certificate Status, Gold Settings, and My AI Settings.",
            "Per-user settings (e.g. dashboard widget visibility, reminder thresholds) are stored per-user and do not affect other users.",
        ],
    ),
    _sec(
        "19",
        "Languages",
        1,
        "Manage the list of languages available in the application and set the default language for new users. "
        "Supported languages: Arabic (ar), English (en), French (fr), German (de).",
        steps=[
            "Go to Settings → Languages.",
            "Toggle languages on or off in the available-languages list.",
            "Set the default language for newly registered users.",
            "Save; the change takes effect on the next page load.",
        ],
        notes=[
            "Translation files are JSON-based and loaded per-language at runtime.",
            "Disabling a language removes it from the language switcher for all users.",
        ],
    ),
    _sec(
        "20",
        "Expense Categories",
        1,
        "Define the categories used to classify expenses. Each category has a name, an icon (emoji), "
        "and is scoped to your user account. Expense Categories now lives inside Settings: it is the "
        "Expense Categories tab, opened from Settings > Expense Categories (Settings > Languages > Expense Categories > Companies) "
        "and protected by the same Expense Categories permission as before.",
        steps=[
            "Open Settings, then open the Expense Categories tab (after Languages, before Companies).",
            "Click Add Category and enter a name and choose an icon.",
            "Edit or delete categories as needed.",
            "Categories are available as dropdown options in the Expense and Budget forms.",
            "Old links to #expense-categories redirect to the Expense Categories tab.",
        ],
        notes=[
            "Default categories are seeded on first login (Food, Transport, Utilities, Rent, Entertainment, Health, Shopping, Other).",
            "Deleting a category does not delete existing expenses; they retain a reference to the deleted category name.",
        ],
    ),
    _sec(
        "21",
        "Companies",
        1,
        "Manage the list of companies (employers) available in the Employment page and the Financial Advisor. "
        "Each company has a name and an optional industry tag.",
        steps=[
            "Go to Settings → Companies.",
            "Click Add Company and enter a name.",
            "Edit or delete companies as needed.",
            "Companies appear in the Employment page employer dropdown.",
        ],
        notes=[
            "Deleting a company does not delete existing salary entries; they retain the company name.",
        ],
    ),
    _sec(
        "22",
        "Banks",
        1,
        "Manage the list of banks available in the Balance, Bank Certificates, and Employment pages. "
        "Each bank has a name and an optional short code.",
        steps=[
            "Go to Settings → Banks.",
            "Click Add Bank and enter a name and optional code.",
            "Edit or delete banks as needed.",
            "Banks appear in the Balance account form and the Bank Certificate modal.",
        ],
        notes=[
            "Deleting a bank does not delete existing accounts or certificates; they retain the bank name.",
        ],
    ),
    _sec(
        "23",
        "Currency",
        1,
        "Manage the list of currencies available throughout the application and set the base (home) currency. "
        "Each currency has a code, name, flag emoji, and an optional exchange rate against the base currency.",
        steps=[
            "Go to Settings → Currency.",
            "Click Add Currency and enter: code (e.g. USD), name, flag emoji, and exchange rate.",
            "Set the base (home) currency — all amounts are normalised to this for reporting.",
            "Enable or disable multi-currency mode.",
            "Save; the change propagates to all forms and reports.",
        ],
        notes=[
            "The base currency is used for net-worth aggregation, budget limits, and report totals.",
            "Exchange rates can be refreshed from the internet via the Exchange Rates page.",
        ],
    ),
    _sec(
        "24",
        "Users",
        1,
        "Sysadmin-only. Create, edit, suspend, and delete user accounts. Assign roles, toggle the "
        "is_sysadmin flag, and manage account status.",
        steps=[
            "Go to Settings → Users (visible only to sysadmins).",
            "Click Add User and enter: name, email, password, and role.",
            "Edit a user to change their role, toggle sysadmin, or suspend the account.",
            "Delete a user (soft-delete with a 30-day grace period for restoration).",
        ],
        notes=[
            "⚠️ Sysadmin only — this tab cannot be granted to any role.",
            "Suspended users cannot log in but their data is retained.",
            "The is_sysadmin flag grants access to all five sysadmin-only tabs.",
        ],
        sysadmin_only=True,
    ),
    _sec(
        "25",
        "Roles",
        1,
        "Sysadmin-only. Create and manage custom roles. Each role is a named collection of permission keys "
        "(main-app pages + settings tabs). Assign roles to users to control their access.",
        steps=[
            "Go to Settings → Roles (visible only to sysadmins).",
            "Click Add Role and enter a name and description.",
            "Check the permission keys to grant (main-app pages and settings tabs).",
            "Save; the role is now available in the Users tab for assignment.",
            "Edit a role to add or remove permissions; changes apply immediately to all users with that role.",
        ],
        notes=[
            "⚠️ Sysadmin only — this tab cannot be granted to any role.",
            "The Member role is the default for self-registered users and cannot be deleted.",
            "Permission keys are additive: a user's effective access is the union of their role's keys and any per-user overrides.",
        ],
        sysadmin_only=True,
    ),
    _sec(
        "26",
        "Billing Plans",
        1,
        "Sysadmin-only. Manage subscription plans, prices (per currency), the payment gateway "
        "(Paymob or Stripe), gateway test, customer list, trial settings, invoices, and upgrade requests.",
        steps=[
            "Go to Settings → Billing Plans (visible only to sysadmins).",
            "Manage plans: add, edit, activate/deactivate, and delete subscription plans.",
            "Set prices per plan per currency (prices use the currencies configured in Settings → Currency).",
            "Configure the payment gateway: select Paymob or Stripe and enter the API keys.",
            "Run a gateway test to verify the connection.",
            "View the customer list with subscription status (trialing, active, past_due, canceled, expired, suspended).",
            "Configure trial settings (default 14 days).",
            "Review invoices (pending, paid, failed, refunded, void).",
            "Process upgrade requests submitted by customers.",
        ],
        notes=[
            "⚠️ Sysadmin only — this tab cannot be granted to any role.",
            "API keys are encrypted at rest and never returned by the API (only an 'is_set' flag).",
            "Subscription access is granted for statuses: trialing, active, past_due.",
        ],
        sysadmin_only=True,
    ),
    _sec(
        "27",
        "Email Templates",
        1,
        "Configure SMTP settings and manage the email templates used for account verification, "
        "password reset, and notification emails.",
        steps=[
            "Go to Settings → Email Templates.",
            "Enter SMTP host, port, username, password, and sender email.",
            "Enable or disable the console fallback (log emails to server console instead of sending).",
            "Edit the body and subject of each email template (verification, reset, notification).",
            "Save and send a test email to verify the configuration.",
        ],
        notes=[
            "SMTP credentials are encrypted at rest and never returned by the API.",
            "The console fallback is useful during development when no SMTP server is available.",
        ],
    ),
]
