from ..common import _sec

PART = [
    _sec(
        "28",
        "Translations",
        1,
        "Manage the translation strings for each supported language. Edit, add, or remove key-value pairs "
        "in the JSON translation files.",
        steps=[
            "Go to Settings → Translations.",
            "Select a language from the dropdown.",
            "Edit the translation value for any key.",
            "Add new keys for UI strings that are not yet translated.",
            "Save; the changes are applied on the next page load.",
        ],
        notes=[
            'Translation files are JSON: { "key": "translated value" }.',
            "Untranslated keys fall back to the English (default) value.",
        ],
    ),
    _sec(
        "29",
        "Translation Coverage",
        1,
        "View a report of translation coverage per language: total keys, translated keys, missing keys, "
        "and coverage percentage. Helps identify gaps before releasing a new language.",
        steps=[
            "Go to Settings → Translation Coverage.",
            "Review the coverage table: language, total keys, translated, missing, percentage.",
            "Click a language to see the list of missing keys.",
            "Add the missing translations in the Translations tab.",
        ],
        notes=[
            "Coverage is calculated as (translated keys / total keys) × 100 %.",
            "A key is considered translated if its value is non-empty and differs from the English fallback.",
        ],
    ),
    _sec(
        "30",
        "Reminders",
        1,
        "Configure reminder rules for certificate maturity, insurance expiry, vehicle license expiry, "
        "property tax, salary day, salary unpaid, and custom reminders. Each rule has a name, type, "
        "days-before threshold, and an optional custom message.",
        steps=[
            "Go to Settings → Reminders.",
            "Click Add Rule and select a type: Certificate Maturity, Insurance Expiry, Vehicle License Expiry, Property Tax, Salary Day, Salary Unpaid, or Custom.",
            "Set the days-before threshold (e.g. remind 30 days before certificate maturity).",
            "For salary rules, set the trigger (day of month, days before end of month, days after start of month) and the salary day.",
            "Enable or disable the rule.",
            "Active reminders appear in the dashboard banner and the Reminders page.",
        ],
        notes=[
            "Reminder checking is enabled by default; disable it in your per-user settings if needed.",
            "Certificate expiry warning days are configurable per-user (default 30).",
            "Reminders are evaluated on every page load; there is no background scheduler.",
        ],
    ),
    _sec(
        "31",
        "Certificate Status",
        1,
        "Manage the status options available for bank certificates (e.g. Active, Matured, Redeemed, Cancelled). "
        "These statuses appear in the Bank Certificate modal dropdown.",
        steps=[
            "Go to Settings → Certificate Status.",
            "Add, edit, or delete status options.",
            "Reorder statuses to control their display order in the dropdown.",
            "Save; the changes appear in the Bank Certificate form.",
        ],
        notes=[
            "Deleting a status does not delete existing certificates; they retain the status value.",
        ],
    ),
    _sec(
        "32",
        "Gold Settings",
        1,
        "Manage the gold types and purities available in the Gold Price page and the Fixed Assets gold "
        "valuation. Configure which carats are displayed and their purity percentages.",
        steps=[
            "Go to Settings → Gold Settings.",
            "Manage gold types (e.g. jewelry, bars, coins).",
            "Manage purities: 24K (99.9 %), 22K (91.7 %), 21K (87.5 %), 18K (75.0 %).",
            "Enable or disable specific purities in the Gold Price page.",
            "Save; the changes propagate to the Gold Price page and Fixed Assets gold valuation.",
        ],
        notes=[
            "Purity percentages are used to calculate the pure-gold value of an alloy.",
            "The Gold Price page displays only the enabled purities.",
        ],
    ),
    _sec(
        "33",
        "Property Valuation",
        1,
        "Configure the property-valuation data source for real-estate assets. Supports a local rate map "
        "(scraped from AqarMap), an external API provider, and a configured market-rate provider. "
        "Also manages map tile URL and attribution for the asset map view.",
        steps=[
            "Go to Settings → Property Valuation.",
            "Configure the provider order: local rate map, external API, or configured market rate.",
            "Enable or disable the external API provider and enter the URL, result path, timeout, and headers.",
            "Set the map tile URL and attribution for the asset map view.",
            "Save; the changes apply to the Fixed Assets property valuation.",
        ],
        notes=[
            "The local rate map is scraped from AqarMap (aqarmap.com) via a Python management command.",
            "Every scrape (button or management command) updates the saved rate map and each user's own copy; districts AqarMap does not return stay on the built-in baseline.",
            "AqarMap is behind anti-bot protection, so the scrape tries three methods in turn: a Chrome-like client (curl_cffi), cloudscraper, then a real headless Chromium (Playwright); it moves on as soon as one is refused.",
            "Map tile settings are per-user (stored in USER_SCOPED_SETTING_KEYS).",
            "Valuation history is retained for each asset to track appreciation over time.",
        ],
    ),
    _sec(
        "34",
        "Dashboard (Settings)",
        1,
        "Control which widgets are displayed on the main Dashboard page. Toggles are per-user and "
        "persist across sessions.",
        steps=[
            "Go to Settings → Dashboard.",
            "Toggle: Show Certificates, Show Reminders, Show Salary.",
            "Save; the dashboard updates on the next page load.",
        ],
        notes=[
            "These settings are per-user (stored in USER_SCOPED_SETTING_KEYS).",
            "All three widgets are enabled by default.",
        ],
    ),
    _sec(
        "35",
        "Backup & Restore",
        1,
        "Create, download, upload, and restore database backups. Supports client-side download (Save dialog), "
        "client-side upload (Open dialog), and server-side backup management (list, restore, delete).",
        steps=[
            "Go to Settings → Backup & Restore.",
            "Click Create & Download Backup to generate a portable archive of your database.",
            "Upload a previously saved backup file to restore it.",
            "View the server-side backup list (filename, size, date).",
            "Click Restore to restore a server-side backup (overwrites current data).",
            "Click Delete to remove a server-side backup.",
        ],
        notes=[
            "Backups include all data: accounts, transactions, assets, settings, and Arabic notes.",
            "Restoring a backup is destructive: all current data is replaced.",
            "The backup file is a JSON archive with a manifest for integrity verification.",
        ],
    ),
    _sec(
        "36",
        "Documentation",
        1,
        "Generate and manage the WealthFlow documentation set: user guide, admin guide, and technical guide. "
        "The documentation engine captures screenshots, renders HTML/PDF/DOCX/Markdown, and validates "
        "inventory coverage.",
        steps=[
            "Go to Settings → Documentation.",
            "Select the guide type: User, Admin, or Technical.",
            "Select the language and theme (Dark, Midnight or Light).",
            "Click Generate to run the documentation engine.",
            "Download the generated file (HTML, PDF, DOCX, or Markdown).",
            "View the generation history and validation results.",
        ],
        notes=[
            "The documentation engine uses Playwright for screenshot capture and rendering.",
            "Inventory coverage validation ensures every page and modal is documented.",
            "Generated files are stored on the server and can be re-downloaded from the history.",
        ],
    ),
]
