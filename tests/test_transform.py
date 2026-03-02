import pytest
import pandas as pd
from src.transform import parse_height, parse_reach, parse_weight, transform_fighters, transform_fights


class TestParseHeight:
    """Unit tests for parse_height function."""

    def test_valid_height(self):
        """Standard UFC height format should parse correctly."""
        assert parse_height("5' 11\"") == 71.0

    def test_six_feet(self):
        """Six feet even should return 72.0 inches."""
        assert parse_height("6' 0\"") == 72.0

    def test_missing_value(self):
        """NaN or None input should return None."""
        assert parse_height(None) is None
        assert parse_height("--") is None

    def test_unexpected_format(self):
        """Completely unexpected format should return None, not raise."""
        assert parse_height("180cm") is None


class TestParseReach:
    """Unit tests for parse_reach function."""

    def test_valid_reach(self):
        """Standard reach format should parse correctly."""
        assert parse_reach('72"') == 72.0

    def test_missing_value(self):
        """NaN or None input should return None."""
        assert parse_reach(None) is None

    def test_unexpected_format(self):
        """Non-numeric string should return None, not raise."""
        assert parse_reach("--") is None


class TestParseWeight:
    """Unit tests for parse_weight function."""

    def test_valid_weight(self):
        """Standard weight format should parse correctly."""
        assert parse_weight("155 lbs.") == 155.0

    def test_missing_value(self):
        """NaN or None input should return None."""
        assert parse_weight(None) is None

    def test_unexpected_format(self):
        """Non-numeric string should return None, not raise."""
        assert parse_weight("--") is None


class TestTransformFighters:
    """Integration tests for transform_fighters function."""

    def get_sample_df(self):
        """Return a minimal valid fighter DataFrame for testing."""
        return pd.DataFrame({
            'fighter': ['Jon Jones', 'Conor McGregor', None],
            'height': ["6' 4\"", "5' 9\"", None],
            'reach': ['84"', '74"', None],
            'weight': ['248 lbs.', '155 lbs.', None],
            'dob': ['Jul 19, 1987', 'Jul 14, 1988', None]
        })

    def test_drops_null_fighter_names(self):
        """Rows with no fighter name should be dropped."""
        df = transform_fighters(self.get_sample_df())
        assert df['fighter'].isna().sum() == 0
        assert len(df) == 2

    def test_column_names_lowercased(self):
        """All column names should be lowercase with underscores."""
        df = transform_fighters(self.get_sample_df())
        for col in df.columns:
            assert col == col.lower()
            assert ' ' not in col

    def test_height_parsed(self):
        """Height should be parsed to inches as float."""
        df = transform_fighters(self.get_sample_df())
        assert df.loc[df['fighter'] == 'Jon Jones', 'height_in'].values[0] == 76.0

    def test_dob_is_datetime(self):
        """DOB column should be datetime type."""
        df = transform_fighters(self.get_sample_df())
        assert pd.api.types.is_datetime64_any_dtype(df['dob'])