import pandas as pd

CATEGORY_WEIGHTS = {
    "growth": 20,
    "profitability": 20,
    "returns": 20,
    "leverage": 15,
    "liquidity": 10,
    "cash_flow": 15,
}

def _latest_value(dataframe, column):
    """Return the latest available numeric value from a DataFrame column."""

    if not isinstance(dataframe, pd.DataFrame):
        return None
    if dataframe.empty or column not in dataframe.columns:
        return None
    values = pd.to_numeric(dataframe[column], errors="coerce").dropna()
    if values.empty:
        return None
    return float(values.iloc[-1])


def _latest_metric_value(dataframe, metric, column):
    """Get the latest value for a specific financial metric."""

    if not isinstance(dataframe, pd.DataFrame):
        return None
    if dataframe.empty or "metric" not in dataframe.columns:
        return None
    rows = dataframe[dataframe["metric"] == metric]
    if rows.empty or column not in rows.columns:
        return None
    values = pd.to_numeric(rows[column], errors="coerce").dropna()
    if values.empty:
        return None
    return float(values.iloc[-1])


def _score_growth(value):
    if value is None:
        return None
    if value >= 20:
        return 100
    if value >= 10:
        return 80
    if value >= 0:
        return 60
    if value >= -10:
        return 30
    return 0

def _score_margin(value):
    if value is None:
        return None
    if value >= 20:
        return 100
    if value >= 15:
        return 80
    if value >= 10:
        return 60
    if value > 0:
        return 40
    return 0

def _score_return(value):
    if value is None:
        return None
    if value >= 20:
        return 100
    if value >= 15:
        return 80
    if value >= 10:
        return 60
    if value > 0:
        return 40
    return 0

def _score_debt_to_equity(value):
    if value is None or value < 0:
        return None
    if value <= 0.3:
        return 100
    if value <= 0.5:
        return 80
    if value <= 1:
        return 60
    if value <= 2:
        return 30
    return 0

def _score_current_ratio(value):
    if value is None or value < 0:
        return None
    if value >= 2:
        return 100
    if value >= 1.5:
        return 80
    if value >= 1:
        return 60
    return 20

def _score_quick_ratio(value):
    if value is None or value < 0:
        return None
    if value >= 1.5:
        return 100
    if value >= 1:
        return 80
    if value >= 0.7:
        return 60
    return 20

def _score_cash_conversion(value):
    if value is None:
        return None
    if value >= 1.2:
        return 100
    if value >= 1:
        return 80
    if value >= 0.8:
        return 60
    if value >= 0.5:
        return 30
    return 0

def _score_free_cash_flow(value):
    if value is None:
        return None
    return 100 if value > 0 else 0

def _average_available(scores):
    available = [score for score in scores if score is not None]

    if not available:
        return None

    return sum(available) / len(available)


def calculate_financial_score(analysis_data):
    """
    Calculate a transparent financial performance score out of 100.

    Data coverage reflects the proportion of individual scoring
    metrics that have valid values.

    Missing metrics are excluded from category scores.
    Missing categories are excluded from the overall weighted score.

    This score assesses financial fundamentals only. It is not
    an investment recommendation.
    """

    if not isinstance(analysis_data, dict):
        raise TypeError("Analysis data must be a dictionary.")

    growth = analysis_data.get("growth_analysis")
    profitability = analysis_data.get("profitability_analysis")
    health = analysis_data.get("financial_health_analysis")
    balance = analysis_data.get("balance_sheet_analysis")
    cash_flow = analysis_data.get("cash_flow_analysis")

    metric_scores = {
        "revenue_growth": _score_growth(
            _latest_metric_value(growth, "revenue", "yoy_growth_pct")
        ),
        "net_income_growth": _score_growth(
            _latest_metric_value(growth, "net_income", "yoy_growth_pct")
        ),
        "operating_margin": _score_margin(
            _latest_value(profitability, "operating_profit_margin_pct")
        ),
        "net_margin": _score_margin(
            _latest_value(profitability, "net_profit_margin_pct")
        ),
        "roe": _score_return(
            _latest_value(health, "roe_pct")
        ),
        "roce": _score_return(
            _latest_value(health, "roce_pct")
        ),
        "debt_to_equity": None,
        "current_ratio": None,
        "quick_ratio": None,
        "free_cash_flow": _score_free_cash_flow(
            _latest_value(cash_flow, "free_cash_flow")
        ),
        "cash_conversion": _score_cash_conversion(
            _latest_value(cash_flow, "cash_conversion_ratio")
        ),
    }

    debt_ratio = _latest_value(balance, "debt_to_equity")

    if debt_ratio is None:
        debt_ratio = _latest_value(health, "debt_to_equity")

    metric_scores["debt_to_equity"] = _score_debt_to_equity(
        debt_ratio
    )

    current_ratio = _latest_value(balance, "current_ratio")

    if current_ratio is None:
        current_ratio = _latest_value(health, "current_ratio")

    quick_ratio = _latest_value(balance, "quick_ratio")

    if quick_ratio is None:
        quick_ratio = _latest_value(health, "quick_ratio")

    metric_scores["current_ratio"] = _score_current_ratio(
        current_ratio
    )

    metric_scores["quick_ratio"] = _score_quick_ratio(
        quick_ratio
    )

    category_metrics = {
        "growth": [
            "revenue_growth",
            "net_income_growth",
        ],
        "profitability": [
            "operating_margin",
            "net_margin",
        ],
        "returns": [
            "roe",
            "roce",
        ],
        "leverage": [
            "debt_to_equity",
        ],
        "liquidity": [
            "current_ratio",
            "quick_ratio",
        ],
        "cash_flow": [
            "free_cash_flow",
            "cash_conversion",
        ],
    }

    category_scores = {}

    for category, metrics in category_metrics.items():
        category_scores[category] = _average_available([
            metric_scores[metric]
            for metric in metrics
        ])

    available_categories = {
        category: score
        for category, score in category_scores.items()
        if score is not None
    }

    if not available_categories:
        raise ValueError(
            "Insufficient financial data to calculate a score."
        )

    available_weight = sum(
        CATEGORY_WEIGHTS[category]
        for category in available_categories
    )

    weighted_score = sum(
        score * CATEGORY_WEIGHTS[category]
        for category, score in available_categories.items()
    )

    overall_score = weighted_score / available_weight

    # Coverage is based on individual metrics, not categories.
    available_metrics = sum(
        score is not None
        for score in metric_scores.values()
    )

    total_metrics = len(metric_scores)

    data_coverage_pct = (
        available_metrics / total_metrics
    ) * 100

    strengths = []
    weaknesses = []

    for category, score in available_categories.items():
        if score >= 75:
            strengths.append(
                category.replace("_", " ").title()
            )
        elif score < 40:
            weaknesses.append(
                category.replace("_", " ").title()
            )

    return {
        "overall_score": round(overall_score, 2),
        "category_scores": {
            category: round(score, 2)
            if score is not None else None
            for category, score in category_scores.items()
        },
        "metric_scores": {
            metric: round(score, 2)
            if score is not None else None
            for metric, score in metric_scores.items()
        },
        "available_metrics": available_metrics,
        "total_metrics": total_metrics,
        "data_coverage_pct": round(data_coverage_pct, 2),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "scoring_note": (
            "Score reflects available financial fundamentals only. "
            "Missing metrics are excluded and reported through "
            "metric-level data coverage. This is not a buy or sell "
            "recommendation."
        ),
    }
