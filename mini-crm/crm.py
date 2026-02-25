"""
Mini CRM - Core Engine
Provides CRUD operations for Customers, Interactions, and Deals.
Data is persisted as CSV files inside the `data/` directory.
"""

import os
import pandas as pd
from typing import Optional, List

from models import Customer, Interaction, Deal

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CUSTOMERS_FILE   = os.path.join(DATA_DIR, "customers.csv")
INTERACTIONS_FILE = os.path.join(DATA_DIR, "interactions.csv")
DEALS_FILE       = os.path.join(DATA_DIR, "deals.csv")


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _load(filepath: str, columns: List[str]) -> pd.DataFrame:
    if os.path.exists(filepath):
        return pd.read_csv(filepath, dtype=str)
    return pd.DataFrame(columns=columns)


def _save(df: pd.DataFrame, filepath: str) -> None:
    df.to_csv(filepath, index=False)


# ---------------------------------------------------------------------------
# Customer operations
# ---------------------------------------------------------------------------

CUSTOMER_COLS = ["customer_id", "name", "email", "company", "phone",
                 "status", "industry", "created_at"]


def add_customer(name: str, email: str, company: str,
                 phone: str = None, status: str = "lead",
                 industry: str = None) -> Customer:
    df = _load(CUSTOMERS_FILE, CUSTOMER_COLS)
    if email in df["email"].values:
        raise ValueError(f"Customer with email '{email}' already exists.")
    customer = Customer(name=name, email=email, company=company,
                        phone=phone, status=status, industry=industry)
    df = pd.concat([df, pd.DataFrame([customer.to_dict()])], ignore_index=True)
    _save(df, CUSTOMERS_FILE)
    return customer


def get_customer(customer_id: str) -> Optional[Customer]:
    df = _load(CUSTOMERS_FILE, CUSTOMER_COLS)
    row = df[df["customer_id"] == customer_id]
    if row.empty:
        return None
    return Customer.from_dict(row.iloc[0].to_dict())


def list_customers(status: str = None) -> pd.DataFrame:
    df = _load(CUSTOMERS_FILE, CUSTOMER_COLS)
    if status:
        df = df[df["status"] == status]
    return df.reset_index(drop=True)


def update_customer(customer_id: str, **kwargs) -> bool:
    df = _load(CUSTOMERS_FILE, CUSTOMER_COLS)
    mask = df["customer_id"] == customer_id
    if not mask.any():
        return False
    allowed = {"name", "email", "company", "phone", "status", "industry"}
    for key, val in kwargs.items():
        if key in allowed:
            df.loc[mask, key] = val
    _save(df, CUSTOMERS_FILE)
    return True


def delete_customer(customer_id: str) -> bool:
    df = _load(CUSTOMERS_FILE, CUSTOMER_COLS)
    before = len(df)
    df = df[df["customer_id"] != customer_id]
    if len(df) == before:
        return False
    _save(df, CUSTOMERS_FILE)
    # Cascade-delete related interactions and deals
    interactions = _load(INTERACTIONS_FILE, INTERACTION_COLS)
    _save(interactions[interactions["customer_id"] != customer_id], INTERACTIONS_FILE)
    deals = _load(DEALS_FILE, DEAL_COLS)
    _save(deals[deals["customer_id"] != customer_id], DEALS_FILE)
    return True


# ---------------------------------------------------------------------------
# Interaction operations
# ---------------------------------------------------------------------------

INTERACTION_COLS = ["interaction_id", "customer_id", "interaction_type", "notes", "date"]


def log_interaction(customer_id: str, interaction_type: str, notes: str) -> Interaction:
    if get_customer(customer_id) is None:
        raise ValueError(f"No customer found with id '{customer_id}'.")
    interaction = Interaction(customer_id=customer_id,
                              interaction_type=interaction_type, notes=notes)
    df = _load(INTERACTIONS_FILE, INTERACTION_COLS)
    df = pd.concat([df, pd.DataFrame([interaction.to_dict()])], ignore_index=True)
    _save(df, INTERACTIONS_FILE)
    return interaction


def get_interactions(customer_id: str) -> pd.DataFrame:
    df = _load(INTERACTIONS_FILE, INTERACTION_COLS)
    return df[df["customer_id"] == customer_id].reset_index(drop=True)


# ---------------------------------------------------------------------------
# Deal operations
# ---------------------------------------------------------------------------

DEAL_COLS = ["deal_id", "customer_id", "title", "value", "stage",
             "expected_close", "created_at"]


def add_deal(customer_id: str, title: str, value: float,
             stage: str = "prospecting", expected_close: str = None) -> Deal:
    if get_customer(customer_id) is None:
        raise ValueError(f"No customer found with id '{customer_id}'.")
    deal = Deal(customer_id=customer_id, title=title, value=float(value),
                stage=stage, expected_close=expected_close)
    df = _load(DEALS_FILE, DEAL_COLS)
    df = pd.concat([df, pd.DataFrame([deal.to_dict()])], ignore_index=True)
    _save(df, DEALS_FILE)
    return deal


def update_deal(deal_id: str, **kwargs) -> bool:
    df = _load(DEALS_FILE, DEAL_COLS)
    mask = df["deal_id"] == deal_id
    if not mask.any():
        return False
    allowed = {"title", "value", "stage", "expected_close"}
    for key, val in kwargs.items():
        if key in allowed:
            df.loc[mask, key] = val
    _save(df, DEALS_FILE)
    return True


def list_deals(stage: str = None) -> pd.DataFrame:
    df = _load(DEALS_FILE, DEAL_COLS)
    if stage:
        df = df[df["stage"] == stage]
    return df.reset_index(drop=True)
