from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, date, timedelta
from typing import List, Optional
import uuid

class MembershipTier(Enum):
    BASIC = "basic"
    SILVER = "silver"
    GOLD_VIP = "gold_vip"

class ClassCategory(Enum):
    YOGA = "yoga"
    CROSSFIT = "crossfit"
    SPINNING = "spinning"
    PILATES = "pilates"
    PILATES_REFORMER = "pilates_reformer" #add new enum


@dataclass
class MemberProfile:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    full_name: str = ""
    email: str = ""
    tier: MembershipTier = MembershipTier.BASIC
    expiry_date: date = field(default_factory=date.today)
    is_frozen: bool = False

    @property
    def is_subscription_active(self) -> bool:
        return (not self.is_frozen) and (self.expiry_date >= date.today())

@dataclass
class FitnessClass:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = "Morning Yoga Flow"
    category: ClassCategory = ClassCategory.YOGA
    instructor_name: str = "Elena"
    start_time: datetime = field(default_factory=datetime.utcnow)
    duration_minutes: int = 60
    max_capacity: int = 12
    booked_member_ids: List[str] = field(default_factory=list)

    @property
    def is_fully_booked(self) -> bool:
        return len(self.booked_member_ids) >= self.max_capacity

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(minutes=self.duration_minutes)

@dataclass
class PersonalTrainerBooking:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    trainer_name: str = "Coach Jack"
    member_id: str = ""
    scheduled_time: datetime = field(default_factory=datetime.utcnow)
    duration_minutes: int = 60
    session_fee: float = 50.0
