import pytest
import pandas as pd
from src.extract import extract_fighters, extract_fights


class TestExtractFighters:
    """Unit tests for extract_fighters function."""

    def test_returns_dataframe(self):
        """extract_fighters should return a pandas DataFrame."""
        df = extract_fighters()
        assert isinstance(df, pd.DataFrame)

    def test_not_empty(self):
        """DataFrame should contain at least one row."""
        df = extract_fighters()
        assert len(df) > 0

    def test_expected_columns_present(self):
        """Key columns should exist in the raw fighter data."""
        df = extract_fighters()
        for col in ['fighter_name', 'Height', 'Weight', 'Reach', 'DOB']:
            assert col in df.columns


class TestExtractFights:
    """Unit tests for extract_fights function."""

    def test_returns_dataframe(self):
        """extract_fights should return a pandas DataFrame."""
        df = extract_fights()
        assert isinstance(df, pd.DataFrame)

    def test_not_empty(self):
        """DataFrame should contain at least one row."""
        df = extract_fights()
        assert len(df) > 0

    def test_expected_columns_present(self):
        """Key columns should exist in the raw fight data."""
        df = extract_fights()
        for col in ['R_fighter', 'B_fighter', 'date']:
            assert col in df.columns