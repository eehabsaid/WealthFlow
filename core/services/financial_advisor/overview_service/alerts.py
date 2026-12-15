from __future__ import annotations

import datetime
from typing import Dict

from core.models import AssetInsurance
from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.overview_service.context import OverviewContext

_SEVERITY_ICONS = {
    "info": ("bi-info-circle-fill", "alert-info-badge"),
    "success": ("bi-check-circle-fill", "alert-success-badge"),
    "warning": ("bi-exclamation-triangle-fill", "alert-warning-badge"),
    "danger": ("bi-exclamation-triangle-fill", "alert-danger-badge"),
}


def _alert(severity: str, name: str, target_tab: str, params: dict | None = None, icon: str | None = None) -> dict:
    """One alert: text comes only from the i18n keys overview_alert_<name>_title / _desc."""
    default_icon, css_class = _SEVERITY_ICONS[severity]
    alert: Dict[str, object] = {
        "severity": severity,
        "icon": icon or default_icon,
        "class": css_class,
        "title_key": f"overview_alert_{name}_title",
        "desc_key": f"overview_alert_{name}_desc",
        "target_tab": target_tab,
    }
    if params:
        alert["params"] = params
    return alert


def _insurance_alert(ctx: OverviewContext) -> dict:
    """Success only when policies exist and none expired; neutral when none."""
    policies = AssetInsurance.objects.filter(asset__owner=ctx.service.owner)
    total = policies.count()
    expired = policies.filter(expiry_date__lt=ctx.service.today).count()
    tab = "portfolio-optimizer"
    if total == 0:
        return _alert("info", "insurance_none", tab, icon="bi-shield")
    if expired:
        return _alert("warning", "insurance_expired", tab, {"count": expired}, icon="bi-shield-exclamation")
    return _alert("success", "insurance_up_to_date", tab, icon="bi-shield-fill-check")


def _emergency_alert(ctx: OverviewContext) -> dict:
    tab = "cash-flow-forecast"
    if not ctx.has_expense_baseline:
        return _alert("info", "emergency_fund_no_data", tab, icon="bi-piggy-bank")
    params = {"months": round(ctx.emergency_months, 1)}
    if ctx.emergency_months >= advisor_config.get_int("EMERGENCY_FUND_TARGET_MONTHS"):
        return _alert("success", "emergency_fund_healthy", tab, params)
    return _alert("warning", "emergency_fund_low", tab, params)


def _upcoming_mortgage(ctx: OverviewContext) -> dict | None:
    """First mortgage installment due within the configured number of days (None when none is near)."""
    window = advisor_config.get_int("OVERVIEW_MORTGAGE_DUE_DAYS")
    today = ctx.service.today
    for month in ctx.cash_flow_payload.get("timeline", []):
        for event in month.get("events", []):
            if event.get("type") != "mortgage_payment":
                continue
            due = datetime.date.fromisoformat(event["date"])
            if 0 <= (due - today).days <= window:
                return event
    return None


def _alert_sort_key(alert: Dict[str, object]):
    severity_rank = {"danger": 3, "warning": 2, "info": 1, "success": 0}
    params = alert.get("params")
    date_str = str(params.get("date", "")) if isinstance(params, dict) else ""
    try:
        due = datetime.date.fromisoformat(date_str)
    except ValueError:
        due = datetime.date(9999, 12, 31)
    return (-severity_rank.get(str(alert.get("severity")), 0), due)


def build_alerts(ctx: OverviewContext) -> None:
    """Phase 7: Aggregate dynamic Alerts list."""
    alerts = [_emergency_alert(ctx)]

    maturity = ctx.nearest_maturity or {}
    days_left = maturity.get("days_left")
    if days_left is not None and days_left <= advisor_config.get_int("CASHFLOW_MATURITY_SOON_DAYS"):
        alerts.append(_alert(
            "info", "cert_maturing", "cash-flow-forecast",
            {"days": days_left, "amount": float(maturity.get("amount", 0.0)), "date": maturity.get("date", "")},
            icon="bi-clock-fill",
        ))

    spending = ctx.spending_alert
    if spending.get("mode"):
        alerts.append(_alert(spending["level"], f"spending_{spending['mode']}", "spending-intelligence", {"pct": spending["pct"]}))

    mortgage = _upcoming_mortgage(ctx)
    if mortgage:
        alerts.append(_alert(
            "warning", "mortgage_due", "cash-flow-forecast",
            {"amount": abs(float(mortgage.get("amount", 0.0))), "date": mortgage.get("date", "")},
            icon="bi-credit-card-fill",
        ))

    alerts.append(_insurance_alert(ctx))
    ctx.alerts_sorted = sorted(alerts, key=_alert_sort_key)
