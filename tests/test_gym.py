import pytest
from datetime import datetime, date, timedelta
from exceptions import (
    ClassCapacityExceededError, MembershipExpiredOrFrozenError,
    BookingCancellationDeadlineError, TrainerScheduleConflictError
)
from models import MembershipTier
from services import GymFeeCalculator, GymOperationsManager

@pytest.mark.parametrize("tier,locker,towel,months,expected_total", [
    (MembershipTier.BASIC, False, False, 1, 40.0),
    (MembershipTier.SILVER, True, False, 2, 180.0), # (70 + 15) * 2 = 170.0
    (MembershipTier.BASIC, False, False, 12, 384.0),
    (MembershipTier.SILVER, True, False, 12, 864.0),])
def test_subscription_fee_calculations(tier, locker, towel, months, expected_total):
    fee = GymFeeCalculator.calculate_renewal_fee(tier, locker, towel, months)
    assert fee == expected_total

def test_class_capacity_overflow_blocked(spinning_class, active_gold_member):
    manager = GymOperationsManager()
    manager.register_member(active_gold_member)
    manager.register_class(spinning_class)

    # Max capacity is 2
    manager.book_class(active_gold_member.id, spinning_class.id)

    # Create dummy second active member
    from models import MemberProfile
    m2 = MemberProfile(full_name="Member 2", expiry_date=date.today() + timedelta(days=30))
    manager.register_member(m2)
    manager.book_class(m2.id, spinning_class.id)

    # 3rd reservation exceeds limit
    m3 = MemberProfile(full_name="Member 3", expiry_date=date.today() + timedelta(days=30))
    manager.register_member(m3)
    with pytest.raises(ClassCapacityExceededError):
        manager.book_class(m3.id, spinning_class.id)

def test_frozen_member_cannot_book_class(spinning_class, active_gold_member):
    active_gold_member.is_frozen = True
    manager = GymOperationsManager()
    manager.register_member(active_gold_member)
    manager.register_class(spinning_class)

    with pytest.raises(MembershipExpiredOrFrozenError):
        manager.book_class(active_gold_member.id, spinning_class.id)

def test_expired_member_cannot_book_class(spinning_class):
    """Member with past expiry_date must be blocked with MembershipExpiredOrFrozenError."""
    from models import MemberProfile
    expired_member = MemberProfile(
        full_name="Expired Member",
        email="expired@gym.com",
        tier=MembershipTier.BASIC,
        expiry_date=date.today() - timedelta(days=1),   # دیروز منقضی شده
        is_frozen=False
    )
    manager = GymOperationsManager()
    manager.register_member(expired_member)
    manager.register_class(spinning_class)

    with pytest.raises(MembershipExpiredOrFrozenError):
        manager.book_class(expired_member.id, spinning_class.id)

def test_late_cancellation_within_deadline_rejected(spinning_class, active_gold_member):
    manager = GymOperationsManager()
    manager.register_member(active_gold_member)
    manager.register_class(spinning_class)

    manager.book_class(active_gold_member.id, spinning_class.id)

    # Attempt cancellation 1 hour before class (deadline is 2 hours)
    current_time = spinning_class.start_time - timedelta(hours=1)
    with pytest.raises(BookingCancellationDeadlineError):
        manager.cancel_class_booking(active_gold_member.id, spinning_class.id, current_time)

def test_trainer_schedule_collision_detected(active_gold_member):
    manager = GymOperationsManager()
    manager.register_member(active_gold_member)

    slot = datetime(2025, 8, 1, 10, 0, 0)
    manager.schedule_personal_training("Coach Jack", active_gold_member.id, slot, fee=60.0)

    # Overlapping slot from 10:30 to 11:30 with same trainer
    collision_slot = datetime(2025, 8, 1, 10, 30, 0)
    with pytest.raises(TrainerScheduleConflictError):
        manager.schedule_personal_training("Coach Jack", active_gold_member.id, collision_slot, fee=60.0)