import pytest
from memorynotecli.normalize import normalize_category

@pytest.mark.parametrize("input_str,expected", [
    ("Rap Ideas", "rapideas"),
    ("código útil", "codigoutil"),
    ("CAFÉ", "cafe"),
    ("  spaces  ", "spaces"),
    ("my-category", "mycategory"),
    ("123 Testing", "123testing"),
    ("El Niño", "elnino"),
    ("", ""),
    ("!!!", ""),
])
def test_normalize_category(input_str, expected):
    assert normalize_category(input_str) == expected
