import pytest
from datetime import date, datetime, timedelta
from models import MemberProfile, FitnessClass, MembershipTier, ClassCategory

@pytest.fixture
def active_gold_member():
    return MemberProfile(
        full_name="Sarah Connor",
        email="sarah@gym.com",
        tier=MembershipTier.GOLD_VIP,
        expiry_date=date.today() + timedelta(days=90),
        is_frozen=False
    )

@pytest.fixture
def spinning_class():
    return FitnessClass(
        title="High-Intensity Spinning",
        category=ClassCategory.SPINNING,
        instructor_name="Alex",
        start_time=datetime.utcnow() + timedelta(hours=5),
        duration_minutes=45,
        max_capacity=2
    )
