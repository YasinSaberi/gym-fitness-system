class GymException(Exception):
    """Base domain exception for gym operations."""
    pass

class ValidationError(GymException):
    pass

class ClassCapacityExceededError(GymException):
    pass

class MembershipExpiredOrFrozenError(GymException):
    pass

class BookingCancellationDeadlineError(GymException):
    pass

class TrainerScheduleConflictError(GymException):
    pass
