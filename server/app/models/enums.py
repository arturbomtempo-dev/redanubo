import enum


class UserRole(enum.StrEnum):
    STUDENT = 'STUDENT'
    TEACHER = 'TEACHER'
    STAFF = 'STAFF'
    ALUMNI = 'ALUMNI'


class UserStatus(enum.StrEnum):
    ACTIVE = 'ACTIVE'
    INACTIVE = 'INACTIVE'
    PENDING_APPROVAL = 'PENDING_APPROVAL'


class CompetencyCode(enum.StrEnum):
    C1 = 'C1'
    C2 = 'C2'
    C3 = 'C3'
    C4 = 'C4'
    C5 = 'C5'


class EssayStatus(enum.StrEnum):
    SUBMITTED = 'SUBMITTED'
    UNDER_REVIEW = 'UNDER_REVIEW'
    CORRECTED = 'CORRECTED'


class MotivationalTextKind(enum.StrEnum):
    TEXT = 'TEXT'
    IMAGE = 'IMAGE'
