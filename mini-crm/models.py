"""
Mini CRM - Data Models
Defines Customer, Interaction, and Deal dataclasses used throughout the CRM.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class Customer:
    name: str
    email: str
    company: str
    phone: Optional[str] = None
    status: str = "lead"          # lead | active | inactive | churned
    industry: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    customer_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])

    def to_dict(self) -> dict:
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d: dict) -> "Customer":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@dataclass
class Interaction:
    customer_id: str
    interaction_type: str          # call | email | meeting | note
    notes: str
    date: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    interaction_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])

    def to_dict(self) -> dict:
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d: dict) -> "Interaction":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@dataclass
class Deal:
    customer_id: str
    title: str
    value: float
    stage: str = "prospecting"    # prospecting | proposal | negotiation | closed_won | closed_lost
    expected_close: Optional[str] = None
    deal_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d: dict) -> "Deal":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})
