import pytest
from retrieval.query_rewriter import rewrite_query

def test_operating_profit_rewrite():
    result = rewrite_query("What is the operating profit?")

    assert "operating income" in result
    assert "EBIT" in result

def test_net_profit_rewrite():
    result = rewrite_query("What is the net profit?")

    assert "profit after tax" in result
    assert "PAT" in result

def test_revenue_rewrite():
    result = rewrite_query("What is the revenue?")

    assert "sales" in result
    assert "turnover" in result

def test_query_without_synonyms():
    query = "Who is the CEO of Infosys?"

    assert rewrite_query(query) == query

def test_no_duplicate_synonyms():
    query = "What is operating profit and EBIT?"

    result = rewrite_query(query)

    assert result.lower().count("ebit") == 1

def test_empty_query():
    with pytest.raises(ValueError):
        rewrite_query("")

def test_whitespace_query():
    with pytest.raises(ValueError):
        rewrite_query("   ")
