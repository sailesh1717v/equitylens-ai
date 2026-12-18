from analysis.financial_data_validator import validate_financial_data
from analysis.unit_converter import convert_to_display_units
from analysis.growth_analyzer import calculate_growth
from analysis.profitability_analyzer import calculate_profitability_ratios
from analysis.financial_health_analyzer import calculate_financial_health_ratios
from analysis.balance_sheet_analyzer import calculate_balance_sheet_ratios
from analysis.cash_flow_analyzer import calculate_cash_flow_analysis
from analysis.financial_scoring_engine import calculate_financial_score
from analysis.financial_score_interpreter import interpret_financial_score

def process_financial_data(financial_data):
    """
    Validate and prepare company financial statements for analysis.

    Original financial values are preserved.
    Converted values are stored separately in display_value.
    """

    if not isinstance(financial_data, dict):
        raise TypeError("Financial data must be a dictionary.")
    if "financial_statements" not in financial_data:
        raise ValueError("Financial statements are missing.")

    statements = financial_data["financial_statements"]

    if not isinstance(statements, dict) or not statements:
        raise ValueError("Financial statements must be a non-empty dictionary.")

    processed_statements = {}
    validation_reports = {}

    for statement_type, statement_data in statements.items():

        if statement_type not in {"income", "balance", "cashflow"}:
            raise ValueError(f"Invalid statement type: {statement_type}")

        validation = validate_financial_data(statement_data)
        validation_reports[statement_type] = validation

        if not validation["is_valid"]:
            raise ValueError(
                f"Invalid {statement_type} statement: "
                f"{validation['errors']}"
            )

        processed_statements[statement_type] = convert_to_display_units(
            statement_data
        )

    result = financial_data.copy()
    result["financial_statements"] = processed_statements
    result["validation_reports"] = validation_reports

    income_statement = processed_statements.get("income")

    if (
        income_statement is not None
        and income_statement["metric"].isin(
            ["revenue", "net_income"]
        ).any()
    ):
        result["growth_analysis"] = calculate_growth(income_statement)
    else:
        result["growth_analysis"] = None

    if income_statement is not None:
        profitability_metrics = {
            "revenue",
            "gross_profit",
            "operating_income",
            "net_income",
        }

        available_metrics = set(income_statement["metric"])

        if available_metrics.intersection(profitability_metrics):
            result["profitability_analysis"] = (
                calculate_profitability_ratios(income_statement)
            )
        else:
            result["profitability_analysis"] = None
    else:
        result["profitability_analysis"] = None

    balance_statement = processed_statements.get("balance")

    if income_statement is not None and balance_statement is not None:
        result["financial_health_analysis"] = (
            calculate_financial_health_ratios(
                income_statement,
                balance_statement,
            )
        )
    else:
        result["financial_health_analysis"] = None

    
    balance_statement = processed_statements.get("balance")

    if balance_statement is not None:
        balance_metrics = {
            "total_debt",
            "shareholders_equity",
            "current_assets",
            "current_liabilities",
            "inventory",
        }

        available_balance_metrics = set(balance_statement["metric"])

        if available_balance_metrics.intersection(balance_metrics):
            result["balance_sheet_analysis"] = (
                calculate_balance_sheet_ratios(balance_statement)
            )
        else:
            result["balance_sheet_analysis"] = None
    else:
        result["balance_sheet_analysis"] = None

    cashflow_statement = processed_statements.get("cashflow")
    income_statement = processed_statements.get("income")

    cash_flow_analysis = None

    if cashflow_statement is not None and income_statement is not None:
        cash_flow_analysis = calculate_cash_flow_analysis(
            cashflow_statement,
            income_statement,
        )
    result["cash_flow_analysis"] = cash_flow_analysis

    try:
        result["financial_score"] = calculate_financial_score(result)

        result["financial_score_interpretation"] = (
            interpret_financial_score(result["financial_score"])
        )

    except (ValueError, TypeError):
        result["financial_score"] = None
        result["financial_score_interpretation"] = None
    return result
        
