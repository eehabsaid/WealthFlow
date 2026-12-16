from ..common import _sec

PART = [
    _sec(
        "10",
        "Fixed Assets",
        1,
        "Track non-liquid assets: real estate, vehicles, gold holdings, and other assets. Supports photos, "
        "valuation history, acquisition costs, insurance, maintenance, renovations, furniture, rental income, "
        "and sale records.",
        steps=[
            "Click Fixed Assets in the sidebar.",
            "Select an asset type: Real Estate, Vehicles, Gold, or Other Assets.",
            "Click Add Asset and fill in the type-specific fields (address / VIN / weight / description).",
            "Upload photos to document the asset's condition.",
            "Record the acquisition cost, including optional cost categories (lawyer fees, registration, notary, etc.).",
            "Add valuation entries over time to track appreciation or depreciation.",
            "For real estate: add renovation records, furniture inventory, insurance policies, and rental receipts.",
            "For vehicles: add maintenance logs and insurance details.",
            "For gold: the system auto-syncs the current market value using the Gold Price page rates.",
        ],
        notes=[
            "Gold asset values are recalculated automatically when gold prices are refreshed.",
            "Property valuations can be sourced from a configured market-rate provider or an external API (Settings → Property Valuation).",
            "Sold assets are marked with status 'Sold' and excluded from current net worth but retained in history.",
        ],
    ),
    _sec(
        "11",
        "Exchange Rates",
        1,
        "View and refresh foreign-exchange rates. Rates are fetched from open.er-api.com (free, no API key) "
        "and stored in the local database. A Central Bank of Egypt (CBE) scrape can also run locally.",
        steps=[
            "Click Exchange Rates in the sidebar.",
            "Review the featured currency cards (top currencies by priority).",
            "Scroll to the full rate table for all configured currencies.",
            "Click Refresh from Internet to fetch the latest rates from the external API.",
        ],
        notes=[
            "Rates are used by the Balance page for currency-exchange calculations and by reports for multi-currency aggregation.",
            "The refresh button requires an internet connection; the app remains fully functional offline using the last stored rates.",
        ],
    ),
    _sec(
        "12",
        "Gold Price",
        1,
        "Display current gold prices by purity (24K, 22K, 21K, 18K) and by unit (gram, kilogram, ounce, tola). "
        "Prices are fetched from an external API and cached locally.",
        steps=[
            "Click Gold Price in the sidebar.",
            "View the carat cards showing the price per gram for each purity.",
            "Switch units using the unit selector (g, kg, oz, tola).",
            "Click Refresh to fetch the latest prices from the external API.",
        ],
        notes=[
            "Gold asset values in Fixed Assets are auto-updated when prices are refreshed.",
            "Purity percentages: 24K = 99.9 %, 22K = 91.7 %, 21K = 87.5 %, 18K = 75.0 %.",
            "Unit conversions: 1 kg = 1000 g, 1 oz = 31.103 g, 1 tola = 11.664 g.",
        ],
    ),
    _sec(
        "13",
        "Expenses",
        1,
        "Record and categorise daily expenses. Each expense has a date, amount, currency, category, "
        "payment method, and optional description. Expenses feed budgets, reports, and the AI assistant.",
        steps=[
            "Click Expenses in the sidebar.",
            "Click Add Expense and fill in: date, amount, currency, category, payment method, and description.",
            "Filter the list by date range, category, or currency.",
            "Edit or delete existing expenses by clicking the row actions.",
        ],
        notes=[
            "Expenses are the primary input for budget tracking and the Financial Advisor's spending intelligence.",
            "Payment methods: Cash, Card, Bank, Bank Transfer.",
            "Expenses can be imported in bulk via the Import Data page.",
        ],
    ),
    _sec(
        "14",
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
        "15",
        "Budgets",
        1,
        "Set monthly or yearly spending limits per category. Budgets show a progress bar (spent vs limit), "
        "an alert threshold, budget history for past months, and support recurring transactions with auto-posting and due-date alerts.",
        steps=[
            "Click Budgets in the sidebar.",
            "Click Add Budget: choose a category, period (monthly / yearly), amount, and alert threshold (%).",
            "The progress bar turns green → yellow (at threshold) → red (exceeded).",
            "In Budget History, pick a month from the Month selector to see each budget's limit, amount spent, percentage used and whether it was within or over its limit that month.",
            "In the Recurring section, add recurring transactions (e.g. monthly rent) with a frequency and next-run date.",
            "Pause or resume a recurring transaction with the toggle button.",
            "Enable auto-posting on login (Settings → Budgets) to automatically record due recurring transactions.",
        ],
        notes=[
            "Budget alerts appear in the dashboard banner and the Budgets page alert list.",
            "Budget History is saved automatically each time the Budgets page opens. A past period is frozen when it ends, so later edits do not change it.",
            "A period first saved after it ended is marked Estimated: its limit may differ from the one in force at the time.",
            "Deleting a budget keeps its history rows in Budget History.",
            "Alert types: budget_exceeded, budget_threshold, recurring_due_soon, recurring_overdue.",
            "Recurring auto-posting is off by default; enable it in your per-user settings.",
        ],
    ),
    _sec(
        "16",
        "Import Data",
        1,
        "Bulk-import expenses from a CSV or Excel file. The import wizard lets you map columns "
        "(date, amount, description, category), choose a default currency and category, and preview "
        "sample rows before committing.",
        steps=[
            "Click Import Data in the sidebar.",
            "Upload a CSV or Excel file.",
            "Map the file's columns to WealthFlow fields: Date, Amount, Description, Category (optional).",
            "Select the default currency and category for rows that lack explicit values.",
            "Review the preview table (first 10 rows).",
            "Click Import to commit all rows.",
        ],
        notes=[
            "Duplicate detection flags rows that match an existing expense (same date + amount + description).",
            "The import is atomic: either all rows are inserted or none are, on validation failure.",
        ],
    ),
    _sec(
        "17",
        "Reports",
        1,
        "Generate income-vs-expenses analysis reports for a month, a year, or a custom date range. "
        "Reports include charts, category breakdowns, and a PDF export.",
        steps=[
            "Click Reports in the sidebar.",
            "Choose a tab: Monthly, Yearly, or Custom Range.",
            "Select the year (and month, for the Monthly tab) or enter a start/end date (Custom Range).",
            "Review the income vs expenses chart and the category breakdown table.",
            "Click Export PDF to download a formatted report.",
        ],
        notes=[
            "Reports aggregate all expenses and salary income in your base currency.",
            "The PDF export includes the WealthFlow logo, date range, and a summary table.",
        ],
    ),
    _sec(
        "18",
        "Advanced Reports",
        1,
        "Deep-dive analytics across four domains: Salary, Company, Balance, and Certificates. "
        "Each tab provides charts, KPIs, and trend analysis specific to that domain.",
        steps=[
            "Click Advanced Reports in the sidebar.",
            "Select a tab: Salary, Company, Balance, or Certificates.",
            "Review the KPI cards (totals, averages, growth rates).",
            "Interact with the charts (hover for crosshair values, zoom where supported).",
        ],
        notes=[
            "Advanced Reports are read-only; they do not modify any data.",
            "Charts are rendered client-side with a lightweight canvas library (no external CDN required).",
        ],
    ),
    # ── SETTINGS ──────────────────────────────────────────────────────────────
]
