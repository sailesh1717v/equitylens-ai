import pandas as pd
from analysis.peer_comparison import compare_companies

def test_compare_companies():
    company_a = {
        "revenue_growth": 10,
        "net_income_growth": 15,
        "roe_pct": 20,
        "roce_pct": 25,
        "debt_to_equity": 0.3,
        "current_ratio": 2,
        "free_cash_flow": 500,
    }

    company_b = {
        "revenue_growth": 8,
        "net_income_growth": 12,
        "roe_pct": 18,
        "roce_pct": 22,
        "debt_to_equity": 0.5,
        "current_ratio": 1.5,
        "free_cash_flow": 300,
    }

    result = compare_companies(company_a, company_b)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 7
    assert result.loc[0, "Company A"] == 10
    assert result.loc[0, "Company B"] == 8