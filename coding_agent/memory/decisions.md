- 2026-11-21: owner rejected the plan for: i have changed the ai_settings page to be tabbed page, but when i run documentation > Screenshot Capture, it captured the page like the attached !!!!! please pu
- 2026-12-03: Integrate Bedrock through Converse with Bearer API keys in both independent settings domains; keep model ID, region/endpoint, inference JSON, and native-tools capability user-selected, with tools opt-in.
- 2026-12-03: In the VS Code extension, reuse the shared provider/model settings UI but keep API-key entry exclusively in the host's secure command; the webview must not fetch or render secrets.
2026-12-12: Financial Advisor uses one expense baseline (last 3 full months, one-offs excluded) and one liquid-assets definition everywhere; all tunables live in core/services/financial_advisor/advisor_config.py.
2026-12-12: AI code must never import core; core supplies advisor data and batching through the pack extension (ai/packs).
