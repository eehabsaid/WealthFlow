from ..common import _sec

PART = [
    _sec(
        "1",
        "Introduction",
        1,
        "WealthFlow is a single-tenant personal-finance platform built with Django and vanilla JavaScript. "
        "It tracks multi-currency liquid cash, bank balances, high-yield bank certificates, physical gold, "
        "real estate, vehicles, salary income, and expenses. The UI uses Bootstrap 5 with multiple color themes "
        "and supports Arabic, English, French, and German via JSON-based i18n. This guide walks through every "
        "page, feature, and setting in the order you will encounter them.",
        steps=[
            "Read this guide top-to-bottom for a first pass, or jump to a section via the Table of Contents.",
            "Keep the Roles & Permissions Reference (section 40) handy to understand what your role can access.",
            "Use the Glossary (section 41) whenever a term is unfamiliar.",
        ],
        notes=[
            "All data is stored locally in a SQLite database; no data leaves your machine unless you configure an external AI provider.",
            "The application is fully offline-capable once loaded (PWA service worker).",
        ],
    ),
    _sec(
        "2",
        "Getting Started",
        1,
        "Covers account creation, email verification, first login, the default Member role, and initial "
        "configuration of base currency and language.",
        steps=[
            "Open the application URL in your browser and click the Sign Up button.",
            "Enter your name, email address, and a password (minimum 8 characters, at least one digit).",
            "Check your email inbox for a verification link and click it to activate your account.",
            "Log in with your verified email and password.",
            "On first login you are assigned the Member role, which grants access to all main-app pages and a curated set of Settings tabs.",
            "Go to Settings → Languages to choose your preferred display language (Arabic, English, French, or German).",
            "Go to Settings → Currency to set your base currency (the currency all amounts are normalised to for reporting).",
        ],
        notes=[
            "The Member role is the default for all self-registered users. A sysadmin can later promote you to a custom role with additional permissions.",
            "Your base currency affects how multi-currency balances are aggregated in reports and the dashboard.",
            "Email verification is mandatory; unverified accounts cannot log in.",
        ],
    ),
    _sec(
        "3",
        "Navigation & Interface",
        1,
        "Explains the persistent UI chrome: the left sidebar, the top bar, mobile navigation, the date picker, "
        "modals, toast notifications, and right-to-left (RTL) / Arabic layout support.",
        steps=[
            "Use the left sidebar to navigate between main-app pages (Dashboard, WealthFlow AI, Financial Advisor, etc.).",
            "The top bar shows the current page title, a language switcher, a theme toggle that cycles through the available themes (Dark, Midnight, Light), and your user avatar with an account menu.",
            "On screens narrower than 768 px the sidebar collapses into a hamburger menu; tap the icon to open it.",
            "Click any date input to open the custom date picker; it supports month/year navigation and locale-aware labels.",
            "Modals (dialog boxes) appear over the page for add/edit forms; press Escape or click the backdrop to close.",
            "Toast notifications slide in from the top-right to confirm actions (saved, deleted, error).",
            "When Arabic is selected the entire layout mirrors to right-to-left automatically.",
        ],
        notes=[
            "The theme preference is stored per-user and persists across sessions.",
            "All UI strings are translated via data-i18n attributes; the active language is applied on every render.",
            "Keyboard navigation: Tab moves focus through interactive elements; Enter activates buttons and links.",
        ],
    ),
    # ── MAIN APP PAGES ────────────────────────────────────────────────────────
    _sec(
        "4",
        "Dashboard",
        1,
        "The landing page after login. Shows a high-level snapshot of your financial position: net worth, "
        "recent transactions, upcoming reminders, certificate maturities, and salary status. "
        "Which widgets appear is controlled by Settings → Dashboard.",
        steps=[
            "Log in; the Dashboard loads automatically.",
            "Review the net-worth card (total assets minus liabilities, in your base currency).",
            "Check the reminders banner for any upcoming certificate maturities, insurance expiries, or salary-day alerts.",
            "Click any card to drill into the corresponding page (Balance, Bank Certificates, Employment, etc.).",
        ],
        notes=[
            "Toggle which widgets are visible in Settings → Dashboard (show certificates, show reminders, show salary).",
            "The dashboard refreshes data on every page load; there is no auto-polling.",
        ],
    ),
    _sec(
        "5",
        "WealthFlow AI",
        1,
        "An AI-powered chat assistant that answers questions about your financial data using a read-only "
        "pipeline. It can query balances, salary, certificates, gold, expenses, and fixed assets. "
        "Supports streaming responses, a context panel, a prompt library, a knowledge base, and conversation history.",
        steps=[
            "Click WealthFlow AI in the sidebar.",
            "Type a question in the chat input (e.g. 'What is my total net worth?') and press Enter.",
            "Watch the streaming progress indicator while the AI orchestrator runs its investigation loop (up to 5 tool-calling steps).",
            "Open the right-hand context panel to view the knowledge base, prompt library, and capability cards.",
            "Browse or create prompts in the Prompt Library modal for reusable question templates.",
            "View past conversations in the history list; click one to resume it.",
        ],
        notes=[
            "The AI is strictly read-only: it never modifies your data.",
            "Supported providers: Ollama (local), OpenAI, Claude, Gemini, Azure OpenAI, Local model (PyTorch, runs on your own PC). The active provider is set in Settings → AI Advisor (sysadmin) or My AI Settings (per-user).",
            "Instant Data Answers (direct answers) bypass the LLM for simple data lookups, saving tokens.",
            "Multi-agent orchestration lets specialised agents collaborate on complex questions.",
        ],
    ),
    _sec(
        "6",
        "Financial Advisor",
        1,
        "A rule-based (non-AI) analytics engine that provides portfolio overview, cash-flow forecasting, "
        "goal planning, risk analysis, spending intelligence, opportunity detection, scenario planning, "
        "and wealth-growth projections. All calculations run server-side in Python.",
        steps=[
            "Click Financial Advisor in the sidebar.",
            "Use the tab bar to switch between: Overview, Cash Flow, Goal Planning, Risk Analysis, Spending Intelligence, Opportunities, Scenario Planner, and Projections.",
            "In Goal Planning, set a target amount and time horizon; the service calculates the required monthly savings.",
            "In the Scenario Planner, add hypothetical events (e.g. a bonus, a purchase) and compare the projected outcome against your baseline.",
            "Review the Projections tab for long-term wealth-growth forecasts based on your current income, expenses, and asset growth rates.",
        ],
        notes=[
            "All advisor services are deterministic and do not require an AI provider.",
            "Cash-flow forecasts use your salary and recurring expense data.",
            "Opportunity detection surfaces under-utilised certificates, low-yield balances, and tax-advantaged moves.",
        ],
    ),
    _sec(
        "7",
        "Employment / Salary",
        1,
        "Manage your employers, record monthly salary entries, track per-diem (daily allowance) payments, "
        "and view payroll history. Year pills let you jump between calendar years.",
        steps=[
            "Click Employment in the sidebar.",
            "Select or create a company (employer) from the dropdown.",
            "Add a salary entry: month, base amount, bonuses, deductions, and net pay.",
            "Record per-diem payments: date, amount, and reason.",
            "Use the year pills at the top of the page to switch between years.",
            "View the payroll summary table for the selected year.",
        ],
        notes=[
            "Salary data feeds the Financial Advisor's cash-flow and goal-planning services.",
            "Per-diem entries are treated as supplementary income in reports.",
            "You can have multiple employers; each has its own salary history.",
        ],
    ),
    _sec(
        "8",
        "Balance",
        1,
        "Track liquid cash and bank-account balances across multiple currencies. Supports account management, "
        "inter-account transfers, currency exchange, credit-card payments, bank interest accrual, and card renewal fees.",
        steps=[
            "Click Balance in the sidebar.",
            "Use the tab bar: Overview, Accounts, Transfers, Currency Exchange, Bank Interest, Credit Card Payment, Card Renewal Fee, Allocation, Forecasts, Recommendations.",
            "In Accounts, add a new bank or cash account with a name, bank, currency, and opening balance.",
            "In Transfers, move money between your own accounts (source, destination, amount, date).",
            "In Currency Exchange, record a conversion between two of your currencies at a given rate.",
            "In Bank Interest, log interest credited to a certificate or savings account.",
            "In Credit Card Payment, record a payment toward a credit-card balance.",
            "In Card Renewal Fee, log annual card-fee charges.",
        ],
        notes=[
            "All amounts are stored in their original currency and normalised to your base currency for aggregation.",
            "Transfers do not change total net worth; they move value between accounts.",
            "Currency-exchange entries affect the per-currency balances but not total net worth (at the recorded rate).",
        ],
    ),
    _sec(
        "9",
        "Bank Certificates",
        1,
        "Track high-yield bank certificates (fixed deposits): issue date, expiry date, principal amount, "
        "interest rate, interest value, and payout frequency (monthly, quarterly, semi-annually, annually, or at maturity).",
        steps=[
            "Click Bank Certificates in the sidebar.",
            "Click Add Certificate to open the modal.",
            "Fill in: status, bank, currency, issue date, expiry date, amount, interest rate (%), interest value, and frequency.",
            "Save; the certificate appears in the list with a countdown to maturity.",
            "Click a certificate to edit or view its interest history.",
        ],
        notes=[
            "Certificate maturity reminders are generated automatically based on the expiry date and your reminder rules (Settings → Reminders).",
            "Interest can be accrued monthly or paid at maturity, depending on the frequency you select.",
            "Certificates are included in net-worth calculations at their face value plus accrued interest.",
        ],
    ),
]
