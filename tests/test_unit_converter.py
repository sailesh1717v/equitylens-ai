import pandas as pd
import pytest
from analysis.unit_converter import convert_to_display_units

def test_inr_to_crore():
    data = pd.DataFrame({
        "value": [50_000_000],
        "currency": ["INR"]
    })

    result = convert_to_display_units(data)

    assert result.iloc[0]["display_value"] == 5
    assert result.iloc[0]["display_unit"] == "crore"

def test_usd_to_million():
    data = pd.DataFrame({
        "value": [2_000_000],
        "currency": ["USD"]
    })

    result = convert_to_display_units(data)

    assert result.iloc[0]["display_value"] == 2
    assert result.iloc[0]["display_unit"] == "million"

def test_unknown_currency_preserved():
    data = pd.DataFrame({
        "value": [500],
        "currency": ["EUR"]
    })

    result = convert_to_display_units(data)

    assert result.iloc[0]["display_value"] == 500
    assert result.iloc[0]["display_unit"] == "currency_units"

def test_original_values_preserved():
    data = pd.DataFrame({
        "value": [50_000_000],
        "currency": ["INR"]
    })

    result = convert_to_display_units(data)

    assert result.iloc[0]["value"] == 50_000_000

def test_invalid_input():
    with pytest.raises(TypeError):
        convert_to_display_units("invalid data")

def test_missing_columns():
    data = pd.DataFrame({"value": [100]})

    with pytest.raises(ValueError, match="Missing required columns"):
        convert_to_display_units(data)
