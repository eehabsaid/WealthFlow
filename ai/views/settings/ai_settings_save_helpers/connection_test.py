"""Connection test run after saving AI settings — see package docstring."""

from ai.integrations.ai_provider import get_active_ai_provider


def run_ai_settings_connection_test(enabled, model, user=None):
    """Run connection test post-save to report connection status."""
    connection_ok = False
    test_error = None
    if enabled:
        active_provider = get_active_ai_provider(user=user)
        if active_provider:
            conn_res = active_provider.check_connection()
            m_name = (
                getattr(active_provider, "model", "")
                or getattr(active_provider, "deployment", "")
                or model
            )
            model_avail = active_provider.check_model_available(m_name)
            connection_ok = bool(conn_res.get("reachable")) and model_avail
            test_error = (
                conn_res.get("error")
                if not conn_res.get("reachable")
                else (None if model_avail else "Model/Deployment not available")
            )
    return connection_ok, test_error
