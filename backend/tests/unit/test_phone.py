# pytest is used to check that errors are raised
import pytest

# the function we want to test
from app.utils.phone import normalize_phone


# local numbers starting with 0 become +234
def test_local_number():
    # 080 number becomes international format
    assert normalize_phone("0803 123 4567") == "+2348031234567"


# numbers starting with 234 get a plus
def test_country_code_without_plus():
    # add the missing plus sign
    assert normalize_phone("2348031234567") == "+2348031234567"


# numbers already in the right format stay the same
def test_already_international():
    # no change expected
    assert normalize_phone("+2348031234567") == "+2348031234567"


# bad numbers are rejected
def test_invalid_number():
    # letters and short numbers must raise an error
    with pytest.raises(ValueError):
        normalize_phone("abc123")