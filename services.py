from typing import Dict, List
from datetime import datetime, date, timedelta
from exceptions import (
    ValidationError, ClassCapacityExceededError,
    MembershipExpiredOrFrozenError, BookingCancellationDeadlineError,
    TrainerScheduleConflictError
)
from models import (
    MemberProfile, FitnessClass, PersonalTrainerBooking,
    MembershipTier, ClassCategory
)

class GymFeeCalculator:
    TIER_BASE_MONTHLY_RATES = {
        MembershipTier.BASIC: 40.0,
        MembershipTier.SILVER: 70.0,
        MembershipTier.GOLD_VIP: 110.0
    }

    LOCKER_RENTAL_ADDON = 20.0
    ANNUAL_DISCOUNT_RATE = 0.20
    TOWEL_SERVICE_ADDON = 10.0

    @classmethod
    def calculate_renewal_fee(cls, tier: MembershipTier, has_locker: bool, has_towel: bool, months: int) -> float:
        if months <= 0:
            raise ValidationError("Subscription renewal must be at least 1 month.")

        base = cls.TIER_BASE_MONTHLY_RATES.get(tier, 40.0)
        addons = 0.0
        if has_locker:
            addons += cls.LOCKER_RENTAL_ADDON
        if has_towel:
            addons += cls.TOWEL_SERVICE_ADDON

        total = (base + addons) * months
        # 12-month annual loyalty discount of 15%
        if months >= 12:
            total *=  1 - cls.ANNUAL_DISCOUNT_RATE

        return round(total, 2)


class GymOperationsManager:
    CANCELLATION_DEADLINE_HOURS = 2

    def __init__(self):
        self.members: Dict[str, MemberProfile] = {}
        self.classes: Dict[str, FitnessClass] = {}
        self.pt_bookings: List[PersonalTrainerBooking] = []

    def register_member(self, member: MemberProfile) -> None:
        self.members[member.id] = member

    def register_class(self, fit_class: FitnessClass) -> None:
        self.classes[fit_class.id] = fit_class

    def book_class(self, member_id: str, class_id: str) -> None:
        member = self.members.get(member_id)
        fit_class = self.classes.get(class_id)
        if not member or not fit_class:
            raise ValidationError("Member or class does not exist.")

        if not member.is_subscription_active:
            raise MembershipExpiredOrFrozenError("Member subscription is either expired or frozen.")

        if member_id in fit_class.booked_member_ids:
            raise ValidationError("Member already reserved a spot in this class.")

        if fit_class.is_fully_booked:
            raise ClassCapacityExceededError(f"Class '{fit_class.title}' has reached capacity of {fit_class.max_capacity}.")

        fit_class.booked_member_ids.append(member.id)

    def cancel_class_booking(self, member_id: str, class_id: str, current_time: datetime) -> None:
        fit_class = self.classes.get(class_id)
        if not fit_class or member_id not in fit_class.booked_member_ids:
            raise ValidationError("Class reservation record not found.")

        time_to_class = fit_class.start_time - current_time
        # if time_to_class < timedelta(hours=self.CANCELLATION_DEADLINE_HOURS):
        #     raise BookingCancellationDeadlineError("Reservations cannot be cancelled within 2 hours of class.")

        fit_class.booked_member_ids.remove(member_id)

    def schedule_personal_training(self, trainer_name: str, member_id: str, start_time: datetime, fee: float) -> PersonalTrainerBooking:
        member = self.members.get(member_id)
        if not member:
            raise ValidationError("Member does not exist.")

        if not member.is_subscription_active:
            raise MembershipExpiredOrFrozenError("Active membership required for PT scheduling.")

        end_time = start_time + timedelta(minutes=60)

        # Check collision with other trainer sessions
        for existing in self.pt_bookings:
            if existing.trainer_name == trainer_name:
                existing_end = existing.scheduled_time + timedelta(minutes=existing.duration_minutes)
                if (start_time < existing_end) and (existing.scheduled_time < end_time):
                    raise TrainerScheduleConflictError(f"Trainer '{trainer_name}' is already booked in this interval.")

        booking = PersonalTrainerBooking(
            trainer_name=trainer_name,
            member_id=member.id,
            scheduled_time=start_time,
            duration_minutes=60,
            session_fee=fee
        )
        self.pt_bookings.append(booking)
        return booking
