import enum


class UserRole(str, enum.Enum):
    """
    User role enumeration for role-based access control
    """

    STUDENT = 'STUDENT'
    TEACHER = 'TEACHER'
    STAFF = 'STAFF'
    ALUMNI = 'ALUMNI'


class UserStatus(str, enum.Enum):
    """
    User status enumeration for account state management
    """

    ACTIVE = 'ACTIVE'
    INACTIVE = 'INACTIVE'
    PENDING_APPROVAL = 'PENDING_APPROVAL'


class CompetencyCode(str, enum.Enum):
    """
    ENEM evaluation competencies codes
    """

    C1 = 'C1'
    C2 = 'C2'
    C3 = 'C3'
    C4 = 'C4'
    C5 = 'C5'


class EssayStatus(str, enum.Enum):
    """
    Essay lifecycle status
    """

    SUBMITTED = 'SUBMITTED'
    UNDER_REVIEW = 'UNDER_REVIEW'
    CORRECTED = 'CORRECTED'


class MotivationalTextKind(str, enum.Enum):
    """
    Kind of motivational text attached to a theme.

    TEXT holds written content; IMAGE holds an uploaded image whose
    description (stored in ``content``) is what feeds the correction agents.
    """

    TEXT = 'TEXT'
    IMAGE = 'IMAGE'
