from enum import StrEnum

from sqlalchemy import Enum as SAEnum


class Bias(StrEnum):
    LEFT = "left"
    CENTER_LEFT = "center-left"
    CENTER = "center"
    CENTER_RIGHT = "center-right"
    RIGHT = "right"


class SummaryStatus(StrEnum):
    PENDING = "pending"    # waiting for the AI step
    DONE = "done"
    FAILED = "failed"
    FLAGGED = "flagged"    # a reader reported it as inaccurate; will be regenerated


class InteractionType(StrEnum):
    VIEW = "view"
    SKIP = "skip"
    SHARE = "share"
    FLAG_SUMMARY = "flag_summary"


class DigestFrequency(StrEnum):
    OFF = "off"
    DAILY = "daily"
    WEEKLY = "weekly"


def db_enum(enum_cls: type[StrEnum], name: str) -> SAEnum:
    """Store enum values as VARCHAR + CHECK constraint (easier to migrate than native PG enums)."""
    return SAEnum(
        enum_cls,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=20,
        values_callable=lambda e: [m.value for m in e],
    )
