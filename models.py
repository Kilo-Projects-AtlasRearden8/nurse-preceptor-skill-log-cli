"""Data models for the nurse preceptor sign-off log."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional

VALID_SKILLS = ("IV start", "medication pass", "assessment")


def is_valid_date(value: str) -> bool:
    """Return True if value is a valid ISO calendar date (YYYY-MM-DD)."""
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except (TypeError, ValueError):
        return False
    return True


def is_valid_skill(value: str) -> bool:
    """Return True if value is one of the supported competency skills."""
    return value in VALID_SKILLS


@dataclass
class SignOffEntry:
    """A single dated competency sign-off for one nurse."""

    id: str
    nurse_name: str
    skill: str
    date_performed: str
    signed_off: bool = False
    date_signed_off: Optional[str] = None
    preceptor_name: str = ""
    notes: str = ""

    @classmethod
    def create(
        cls,
        nurse_name: str,
        skill: str,
        date_performed: str,
        preceptor_name: str = "",
        notes: str = "",
    ) -> "SignOffEntry":
        if not nurse_name or not nurse_name.strip():
            raise ValueError("nurse_name is required")
        if not is_valid_skill(skill):
            raise ValueError(f"skill must be one of: {', '.join(VALID_SKILLS)}")
        if not is_valid_date(date_performed):
            raise ValueError("date_performed must be a valid date in YYYY-MM-DD format")
        return cls(
            id=str(uuid.uuid4()),
            nurse_name=nurse_name.strip(),
            skill=skill,
            date_performed=date_performed,
            signed_off=False,
            date_signed_off=None,
            preceptor_name=preceptor_name.strip(),
            notes=notes,
        )

    def mark_signed_off(self, signed_off_date: Optional[str] = None) -> None:
        if self.signed_off:
            raise ValueError("entry is already signed off")
        if signed_off_date is not None and not is_valid_date(signed_off_date):
            raise ValueError("signed_off_date must be a valid date in YYYY-MM-DD format")
        if signed_off_date is None:
            signed_off_date = date.today().isoformat()
        self.signed_off = True
        self.date_signed_off = signed_off_date

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nurse_name": self.nurse_name,
            "skill": self.skill,
            "date_performed": self.date_performed,
            "signed_off": self.signed_off,
            "date_signed_off": self.date_signed_off,
            "preceptor_name": self.preceptor_name,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SignOffEntry":
        return cls(
            id=str(data.get("id", "")),
            nurse_name=str(data.get("nurse_name", "")),
            skill=str(data.get("skill", "")),
            date_performed=str(data.get("date_performed", "")),
            signed_off=bool(data.get("signed_off", False)),
            date_signed_off=data.get("date_signed_off"),
            preceptor_name=str(data.get("preceptor_name", "")),
            notes=str(data.get("notes", "")),
        )
