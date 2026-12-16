from ..common import _sec

PART = [
    _sec(
        "37",
        "AI Advisor",
        1,
        "Sysadmin-only. Configure the app-wide AI provider, model, and pipeline settings. Supports "
        "Ollama (local), OpenAI, Claude, Gemini, Azure OpenAI, and Local model (PyTorch). Manages models, datasets, benchmarks, "
        "autonomous learning, permission tiers, and answer validation.",
        steps=[
            "Go to Settings → AI Advisor (visible only to sysadmins).",
            "Select the AI provider: Ollama, OpenAI, Claude, Gemini, Azure OpenAI, or Local model (PyTorch: set its server URL and model name; the key is optional).",
            "Enter the provider-specific settings: model name, API key, base URL, context size, timeout.",
            "Configure sampling parameters: temperature, top-p, top-k, repeat penalty, seed, max tokens.",
            "Set the permission tier: Read Only, Read + Execute, or Read + Execute + Modify.",
            "Enable or disable: Instant Data Answers, Multi-Agent Orchestration, Code Access (admin only).",
            "Set the answer validation mode (flag, warn, block).",
            "Configure the AI investigator mode (auto, manual, disabled).",
            "Run a connection test to verify the provider is reachable.",
            "Manage datasets, benchmarks, and autonomous learning settings.",
        ],
        notes=[
            "⚠️ Sysadmin only — this tab cannot be granted to any role.",
            "API keys are encrypted at rest and never returned by the API.",
            "The AI is strictly read-only by default; the permission tier controls tool-calling capabilities.",
            "Autonomous learning scans the app structure and updates the knowledge base (triggered manually).",
        ],
        sysadmin_only=True,
    ),
    _sec(
        "38",
        "Legal Text",
        1,
        "Sysadmin-only. Edit the Privacy Policy and Terms of Service text shown to users during signup "
        "and in the legal pages. Manage the legal version and consent tracking.",
        steps=[
            "Go to Settings → Legal Text (visible only to sysadmins).",
            "Edit the Privacy Policy text (HTML supported).",
            "Edit the Terms of Service text (HTML supported).",
            "Publish a new version; existing users must re-consent on their next login.",
            "View the consent history per user.",
        ],
        notes=[
            "⚠️ Sysadmin only — this tab cannot be granted to any role.",
            "Users must accept the latest legal version before they can use the app.",
            "Consent is tracked per user with a timestamp and the legal version ID.",
        ],
        sysadmin_only=True,
    ),
    _sec(
        "39",
        "My AI Settings",
        1,
        "Per-user AI settings. Choose whether to use the general (sysadmin-configured) AI settings or "
        "your own. Configure provider, model, sampling parameters, and view your monthly token usage.",
        steps=[
            "Go to Settings → My AI Settings.",
            "Toggle: Use General AI Settings (on = use sysadmin config, off = use your own).",
            "If using your own: select provider (Ollama, OpenAI, Claude, Gemini), enter model and API key.",
            "Configure sampling: temperature, max tokens, context size, timeout, top-p, top-k, repeat penalty, history window, context token budget.",
            "View your monthly token usage and limit (if set by the sysadmin).",
            "Save; the changes apply to your AI chat sessions immediately.",
        ],
        notes=[
            "Only whitelisted keys are editable per-user (see AI_USER_SETTING_KEYS).",
            "Sysadmin-only settings (permission tier, code access, pipeline switches) are never shown here.",
            "Monthly token limits are set by the sysadmin in the AI Advisor tab.",
        ],
    ),
    # ── BACK MATTER ───────────────────────────────────────────────────────────
    _sec(
        "40",
        "Roles & Permissions Reference",
        1,
        "Complete matrix of all permission keys, the roles that include them, and the pages/tabs they unlock. "
        "Use this reference to understand exactly what each role can access.",
        steps=[
            "Review the main-app page permissions (16 pages): Dashboard, WealthFlow AI, Financial Advisor, Employment, Balance, Bank Certificates, Fixed Assets, Exchange Rates, Gold Price, Expenses, Expense Categories (opens the Expense Categories tab inside Settings, after Languages and before Companies), Budgets, Import Data, Reports, Advanced Reports, Settings.",
            "Review the settings-tab permissions (20 tabs): Languages, Companies, Banks, Currency, Users, Roles, Billing Plans, Email Templates, Translations, Translation Coverage, Reminders, Certificate Status, Gold Settings, Property Valuation, Dashboard, Backup & Restore, Documentation, AI Advisor, Legal Text, My AI Settings.",
            "Identify the five sysadmin-only tabs: Users, Roles, Billing Plans, AI Advisor, Legal Text.",
            "Check the Member role's default keys to understand what a new user can access.",
        ],
        notes=[
            "Permission keys are additive: a user's effective access is the union of their role's keys and any per-user overrides.",
            "The is_sysadmin flag is separate from roles and grants access to the five sysadmin-only tabs.",
            "The legacy 'user_management' page key is superseded by the 'settings_users' tab key.",
        ],
    ),
    _sec(
        "41",
        "Glossary",
        1,
        "Definitions of key terms used throughout WealthFlow.",
        notes=[
            "Base Currency: The currency all amounts are normalised to for reporting and aggregation.",
            "Net Worth: Total assets (cash + bank + certificates + gold + fixed assets) minus liabilities.",
            "Per Diem: A daily allowance paid in addition to salary, recorded as supplementary income.",
            "Purity: The percentage of pure gold in an alloy (e.g. 21K = 87.5 %).",
            "Tola: A unit of mass used in South Asian gold markets (1 tola = 11.664 g).",
            "Recurring Transaction: A budget item that auto-posts on a schedule (monthly, weekly, etc.).",
            "Sysadmin: A user with the is_sysadmin flag, granting access to all five sysadmin-only tabs.",
            "Token: A unit of text used by LLMs; monthly token limits cap AI usage per user.",
            "Provider: The AI backend (Ollama, OpenAI, Claude, Gemini, Azure OpenAI, Local model).",
            "Permission Key: A string identifier (e.g. 'settings_billing') that grants access to a page or tab.",
        ],
    ),
    _sec(
        "42",
        "Troubleshooting & FAQ",
        1,
        "Common issues and their resolutions.",
        notes=[
            "Q: I can't see a Settings tab. A: Your role does not include the permission key for that tab. Ask a sysadmin to assign a role that includes it.",
            "Q: The AI chat is slow. A: Check the provider connection in Settings → AI Advisor. Local Ollama models are slower than cloud providers but work offline.",
            "Q: Exchange rates are not updating. A: The refresh button requires an internet connection. Check your network and try again.",
            "Q: Gold prices are stale. A: Click Refresh on the Gold Price page to fetch the latest rates from the external API.",
            "Q: I forgot my password. A: Use the Forgot Password link on the login page. A reset email is sent to your registered address.",
            "Q: My account was suspended. A: Contact a sysadmin to review your account status.",
            "Q: The app is in the wrong language. A: Use the language switcher in the top bar, or set your preferred language in Settings → Languages.",
            "Q: Data was lost after a restore. A: Restoring a backup is destructive. Always create a new backup before restoring.",
        ],
    ),
    _sec(
        "43",
        "Appendix: Shortcuts & Tips",
        1,
        "Keyboard shortcuts and productivity tips.",
        notes=[
            "Tab / Shift+Tab: Navigate between interactive elements.",
            "Enter: Activate the focused button or link.",
            "Escape: Close the active modal or dropdown.",
            "Ctrl+K (or the search icon): Quick-search across pages (if enabled).",
            "Tip: Use the Prompt Library in WealthFlow AI to save frequently asked questions as reusable prompts.",
            "Tip: Enable recurring auto-posting to automatically record monthly rent and subscriptions.",
            "Tip: Use the Scenario Planner in Financial Advisor to model the impact of a bonus or a large purchase before committing.",
            "Tip: Create a backup before any bulk import or restore operation.",
            "Tip: Set your base currency to the one you use most for day-to-day spending to make reports more intuitive.",
        ],
    ),
]
