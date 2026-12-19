import pandas as pd
from transform.silver import filter_dates, normalize_date
from transform.validate import validate_silver


# Testa mina functions, 
def test_normalize_date():
    # Testa att normalisera datum till den första varje månad. 
    raw = pd.Series(["2023-04-12", "2020-11-11"])
    result = normalize_date(raw)
    expected = pd.Series(pd.to_datetime(["2023-04-01", "2020-11-01"]))
    pd.testing.assert_series_equal(result, expected, check_dtype=False)
    


def test_filter_dates():
    df = pd.DataFrame({
        # Första datumet ska inte finnas med, Andra är exakta startdatumet, tredje är slutdatumet och sista ska inte va med.
        "date_key": pd.to_datetime(["2008-12-01", "2009-01-01", "2024-11-01", "2024-12-01"]), 
        "value": [1, 2, 3, 4],
    })
    
    result = filter_dates(df)
    assert len(result) == 2
    assert result["date_key"].min() == pd.Timestamp("2009-01-01")
    assert result["date_key"].max() == pd.Timestamp("2024-11-01") # Kollar att start/slut datum stämmer. 
    
def test_silver_data_quality():
    validate_silver()
    