# pytest is used to check that errors are raised
import pytest

# ValidationError is raised when data breaks a schema rule
from pydantic import ValidationError

# the schemas we want to test
from app.schemas.delivery_zone import DeliveryZoneCreate
from app.schemas.faq import FaqCreate


# a negative delivery fee must be rejected
def test_negative_fee_rejected():
    # fee below 0 breaks the rule
    with pytest.raises(ValidationError):
        DeliveryZoneCreate(area="Ikeja", fee="-100")


# a free delivery zone (fee 0) is allowed
def test_zero_fee_allowed():
    # 0 is a valid fee
    zone = DeliveryZoneCreate(area="Ikeja", fee="0")
    # the fee is stored as 0
    assert zone.fee == 0


# an empty FAQ answer must be rejected
def test_empty_answer_rejected():
    # an empty answer breaks the minimum length rule
    with pytest.raises(ValidationError):
        FaqCreate(question="Do you deliver?", answer="")