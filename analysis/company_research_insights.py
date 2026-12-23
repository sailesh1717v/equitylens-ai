import pandas as pd

def _latest_row(frame):
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        return None

    frame = frame.copy()

    if "reporting_period" in frame.columns:
        frame["reporting_period"] = pd.to_datetime(
            frame["reporting_period"], errors="coerce"
        )
        frame = frame.sort_values("reporting_period")

    return frame.iloc[-1]

def _number(row, key):
    if row is None:
        return None

    value = pd.to_numeric(row.get(key), errors="coerce")

    return None if pd.isna(value) else float(value)

def generate_company_insights(data):
    strengths = []
    risks = []
    checks = []
    growth_metrics = {}

    growth = data.get("growth_analysis")
    health = data.get("financial_health_analysis")
    cash_flow = data.get("cash_flow_analysis")

    if isinstance(growth, pd.DataFrame) and not growth.empty:
        for metric in ["revenue", "net_income"]:
            rows = growth[
                growth["metric"].astype(str).str.lower() == metric
            ]

            latest = _latest_row(rows)

            if latest is not None:
                yoy = _number(latest, "yoy_growth_pct")
                growth_metrics[metric] = yoy

                name = metric.replace("_", " ").title()

                if yoy is not None:
                    if yoy > 0:
                        strengths.append(
                            f"{name} grew {yoy:.2f}% year-over-year."
                        )
                    elif yoy < 0:
                        risks.append(
                            f"{name} declined {abs(yoy):.2f}% year-over-year."
                        )
                    else:
                        checks.append(f"{name} showed no year-over-year growth.")

    latest_health = _latest_row(health)
    latest_cash = _latest_row(cash_flow)

    roe = _number(latest_health, "roe_pct")
    roce = _number(latest_health, "roce_pct")
    debt_equity = _number(latest_health, "debt_to_equity")
    current_ratio = _number(latest_health, "current_ratio")
    quick_ratio = _number(latest_health, "quick_ratio")

    fcf = _number(latest_cash, "free_cash_flow")
    cash_conversion = _number(latest_cash, "cash_conversion_ratio")

    if roe is not None:
        if roe >= 15:
            strengths.append(f"ROE of {roe:.2f}% indicates strong equity returns.")
        elif roe >= 8:
            checks.append(f"ROE of {roe:.2f}% indicates moderate equity returns.")
        else:
            risks.append(f"ROE of {roe:.2f}% indicates weak equity returns.")

    if roce is not None:
        if roce >= 15:
            strengths.append(f"ROCE of {roce:.2f}% indicates efficient capital utilization.")
        elif roce >= 8:
            checks.append(f"ROCE of {roce:.2f}% indicates moderate capital efficiency.")
        else:
            risks.append(f"ROCE of {roce:.2f}% indicates weak capital efficiency.")

    if debt_equity is not None:
        if debt_equity < 0.5:
            strengths.append(f"Debt-to-equity of {debt_equity:.2f} indicates low leverage.")
        elif debt_equity < 1:
            checks.append(f"Debt-to-equity of {debt_equity:.2f} indicates moderate leverage.")
        else:
            risks.append(f"Debt-to-equity of {debt_equity:.2f} indicates elevated leverage.")

    if current_ratio is not None:
        if current_ratio >= 1.5:
            strengths.append(f"Current ratio of {current_ratio:.2f} indicates a reasonable liquidity buffer.")
        elif current_ratio >= 1:
            checks.append(f"Current ratio of {current_ratio:.2f} indicates limited liquidity headroom.")
        else:
            risks.append(f"Current ratio of {current_ratio:.2f} indicates possible short-term liquidity pressure.")

    if quick_ratio is not None and quick_ratio < 1:
        risks.append(f"Quick ratio of {quick_ratio:.2f} indicates limited liquid asset coverage.")

    if fcf is not None:
        if fcf > 0:
            strengths.append("Latest reported free cash flow is positive.")
        elif fcf < 0:
            risks.append("Latest reported free cash flow is negative.")

    if cash_conversion is not None:
        if cash_conversion >= 1:
            strengths.append(f"Cash conversion ratio of {cash_conversion:.2f} indicates operating cash flow covers net income.")
        elif cash_conversion >= 0:
            risks.append(f"Cash conversion ratio of {cash_conversion:.2f} indicates operating cash flow is below net income.")
        else:
            risks.append("Negative cash conversion indicates a potential cash generation concern.")

    revenue_growth = growth_metrics.get("revenue")
    income_growth = growth_metrics.get("net_income")

    if revenue_growth is not None and income_growth is not None:
        if revenue_growth > 0 and income_growth > revenue_growth:
            strengths.append("Net income is growing faster than revenue.")
        elif revenue_growth > 0 and income_growth < 0:
            risks.append("Revenue is growing while net income is declining. Investigate margins and expenses.")
        elif revenue_growth < 0 and income_growth > 0:
            checks.append("Net income is rising despite falling revenue. Investigate cost changes and non-operating income.")
        elif revenue_growth > income_growth > 0:
            checks.append("Revenue growth is outpacing net income growth. Monitor margins and expenses.")

    risk_count = len(risks)

    if risk_count >= 4:
        risk_level = "HIGH"
        overall = "MULTIPLE FINANCIAL RISKS IDENTIFIED"
    elif risk_count >= 2:
        risk_level = "MODERATE"
        overall = "MIXED FINANCIAL SIGNALS WITH RISKS"
    elif risk_count == 1:
        risk_level = "LOW TO MODERATE"
        overall = "MOSTLY POSITIVE WITH A RISK TO MONITOR"
    elif strengths:
        risk_level = "LOW"
        overall = "POSITIVE FINANCIAL SIGNALS"
    else:
        risk_level = "UNKNOWN"
        overall = "INSUFFICIENT DATA FOR ASSESSMENT"

    if not checks and not risks and not strengths:
        checks.append("Insufficient financial data for detailed interpretation.")

    return {
        "overall_assessment": overall,
        "risk_level": risk_level,
        "risk_level": risk_level,
        "strengths": strengths,
        "risks": risks,
        "insights": checks,
        "investor_checks": [
            "Review recent quarterly results and management commentary.",
            "Compare financial ratios with companies in the same industry.",
            "Check valuation, competitive position, and future growth before making investment decisions."
        ],
    }